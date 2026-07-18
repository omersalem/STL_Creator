"""WorkspaceManager — creates and manages Job folders on the local filesystem.

Each job is a self-contained folder under <jobs_root>/job_YYYYMMDD_HHMMSS/.
No database. No cloud. Pure local filesystem.
"""

from __future__ import annotations

import base64
import json
import os
import platform
import re
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

from loguru import logger

from backend.app.core.config import BASE_DIR
from backend.app.schemas.jobs import (
    JobCreate,
    JobResponse,
    JobStatus,
    JobSummary,
    OutputFile,
)
from backend.app.services.validator import run_validation_suite
from src.shared.models import PipelineRequest
from src.shared.router import compose_pipeline_plan

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------

DEFAULT_JOBS_ROOT = BASE_DIR / "jobs"


def _jobs_root() -> Path:
    """Return the jobs root, creating it on first use."""
    DEFAULT_JOBS_ROOT.mkdir(parents=True, exist_ok=True)
    return DEFAULT_JOBS_ROOT


# ---------------------------------------------------------------------------
# Helper: Build workspace.md content
# ---------------------------------------------------------------------------

_WORKSPACE_TEMPLATE = """\
# Job: {job_id}

## Summary

| Field | Value |
|---|---|
| Created | {created_at} |
| Status | {status} |
| Preferred AI | {preferred_ai} |
| Engine Mode | {engine_mode} |
| Quality | {quality} |
| **Selected Skill** | `{selected_skill}` |

## Pipeline Plan

| Field | Value |
|---|---|
| Pipeline | {pipeline} |
| Route Confidence | {route_confidence} |
| Route Reason | {route_reason} |
| Intermediate Artifacts | {intermediate_artifacts} |

Do not generate from `prompt.md` directly. Use the intermediate artifacts listed
above as the execution source.

## User Prompt

{prompt}

## Additional Engineering Instructions

{additional}

## Input Files

{input_files}

## Expected Outputs

{expected_outputs}

---

> This file is the primary entry point for the AI.
> Read this file BEFORE reading job.json.
> Follow the instructions in prompt.md and additional.md exactly.
> **Execute the skill at: `skills/{selected_skill}`**
> Always read skills/common/SYSTEM.md first.
"""


def _build_workspace_md(
    job_id: str,
    created_at: str,
    status: str,
    preferred_ai: str,
    engine_mode: str,
    quality: str,
    prompt: str,
    additional: str,
    input_files: list[str],
    expected_outputs: list[str],
    selected_skill: str | None = None,
    pipeline: str = "unplanned",
    route_confidence: str = "0.00",
    route_reason: str = "pipeline plan not available",
    intermediate_artifacts: list[str] | None = None,
) -> str:
    input_list = "\n".join(f"- `{f}`" for f in input_files) or "_None_"
    output_list = "\n".join(f"- `{o}`" for o in expected_outputs) or "_None_"
    skill_display = selected_skill or "auto (not routed)"
    artifact_list = intermediate_artifacts or []
    artifact_display = "<br>".join(f"`{path}`" for path in artifact_list) or "_None_"
    return _WORKSPACE_TEMPLATE.format(
        job_id=job_id,
        created_at=created_at,
        status=status,
        preferred_ai=preferred_ai,
        engine_mode=engine_mode,
        quality=quality,
        prompt=prompt,
        additional=additional or "_None_",
        input_files=input_list,
        expected_outputs=output_list,
        selected_skill=skill_display,
        pipeline=pipeline,
        route_confidence=route_confidence,
        route_reason=route_reason,
        intermediate_artifacts=artifact_display,
    )


# ---------------------------------------------------------------------------
# Helper: Expected outputs by engine
# ---------------------------------------------------------------------------

_ENGINE_OUTPUTS: dict[str, list[str]] = {
    "cadquery": ["model.step", "model.stl"],
    "blender": ["model.stl", "model.obj"],
    "auto": ["model.stl"],
}


# ---------------------------------------------------------------------------
# WorkspaceManager
# ---------------------------------------------------------------------------


class WorkspaceManager:
    """Creates, reads, lists, and deletes Job folders."""

    # -----------------------------------------------------------------------
    # Create
    # -----------------------------------------------------------------------

    def create_job(self, payload: JobCreate) -> JobResponse:
        """Create a new job folder with all required files and return JobResponse."""
        now = datetime.now()
        job_id = "job_" + now.strftime("%Y%m%d_%H%M%S")
        job_dir = _jobs_root() / job_id

        # Guard against timestamp collision (unlikely but safe)
        if job_dir.exists():
            import time
            time.sleep(1)
            now = datetime.now()
            job_id = "job_" + now.strftime("%Y%m%d_%H%M%S")
            job_dir = _jobs_root() / job_id

        job_dir.mkdir(parents=True, exist_ok=True)
        (job_dir / "input").mkdir()
        (job_dir / "output").mkdir()
        (job_dir / "artifacts").mkdir()

        logger.info(f"Creating job folder: {job_dir}")

        # Save uploaded image if provided
        input_files: list[str] = []
        if payload.image_base64:
            img_path = job_dir / "input" / "reference.png"
            try:
                img_bytes = base64.b64decode(payload.image_base64)
                img_path.write_bytes(img_bytes)
                input_files.append("input/reference.png")
                logger.info(f"Saved uploaded image to {img_path}")
            except Exception as e:
                logger.warning(f"Failed to decode/save uploaded image: {e}")

        pipeline_request = PipelineRequest(
            prompt=payload.prompt,
            additional_instructions=payload.additional_instructions,
            requested_engine=payload.engine_mode,
            quality=payload.quality,
            selected_skill=payload.selected_skill,
        )
        pipeline_plan = compose_pipeline_plan(pipeline_request)
        for artifact in pipeline_plan.intermediate_artifacts:
            artifact_path = job_dir / artifact.path
            artifact_path.parent.mkdir(parents=True, exist_ok=True)
            artifact_path.write_text(artifact.content, encoding="utf-8")

        # Determine expected outputs
        expected = _ENGINE_OUTPUTS.get(pipeline_plan.selected_engine, _ENGINE_OUTPUTS["auto"])

        # Build job.json
        job_data: dict = {
            "id": job_id,
            "created_at": now.isoformat(),
            "status": "pending",
            "preferred_ai": payload.preferred_ai,
            "engine_mode": payload.engine_mode,
            "selected_engine": pipeline_plan.selected_engine,
            "quality": payload.quality,
            "prompt": payload.prompt,
            "additional_instructions": payload.additional_instructions,
            "selected_skill": pipeline_plan.selected_skill,
            "input_files": input_files,
            "expected_outputs": expected,
            "generated_outputs": [],
            "pipeline_plan": pipeline_plan.to_job_metadata(),
            "metadata": {},
        }
        (job_dir / "job.json").write_text(
            json.dumps(job_data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        # Build status.json
        (job_dir / "status.json").write_text(
            json.dumps({"status": "pending"}, indent=2), encoding="utf-8"
        )

        # Build prompt.md
        (job_dir / "prompt.md").write_text(
            f"# User Prompt\n\n{payload.prompt}\n", encoding="utf-8"
        )

        # Build additional.md
        additional_content = (
            payload.additional_instructions.strip()
            if payload.additional_instructions
            else "_No additional instructions provided._"
        )
        (job_dir / "additional.md").write_text(
            f"# Additional Engineering Instructions\n\n{additional_content}\n",
            encoding="utf-8",
        )

        # Build workspace.md (AI reads this FIRST)
        workspace_content = _build_workspace_md(
            job_id=job_id,
            created_at=now.isoformat(),
            status="pending",
            preferred_ai=payload.preferred_ai,
            engine_mode=payload.engine_mode,
            quality=payload.quality,
            prompt=payload.prompt,
            additional=payload.additional_instructions,
            input_files=input_files,
            expected_outputs=expected,
            selected_skill=pipeline_plan.selected_skill,
            pipeline=pipeline_plan.pipeline,
            route_confidence=f"{pipeline_plan.route_confidence:.2f}",
            route_reason=pipeline_plan.route_reason,
            intermediate_artifacts=[
                artifact.path for artifact in pipeline_plan.intermediate_artifacts
            ],
        )
        (job_dir / "workspace.md").write_text(workspace_content, encoding="utf-8")

        logger.info(f"Job '{job_id}' created successfully.")

        return JobResponse(
            id=job_id,
            created_at=now,
            status="pending",
            preferred_ai=payload.preferred_ai,
            engine_mode=payload.engine_mode,
            selected_engine=pipeline_plan.selected_engine,
            quality=payload.quality,
            prompt=payload.prompt,
            additional_instructions=payload.additional_instructions,
            selected_skill=pipeline_plan.selected_skill,
            input_files=input_files,
            expected_outputs=expected,
            generated_outputs=[],
            output_files=[],
            job_folder=str(job_dir.resolve()),
            workspace_md=workspace_content,
            pipeline_plan=pipeline_plan.to_job_metadata(),
        )

    # -----------------------------------------------------------------------
    # Read
    # -----------------------------------------------------------------------

    def get_job(self, job_id: str) -> JobResponse | None:
        """Load and return a full JobResponse from disk, or None if not found."""
        if not re.match(r"^job_\d{8}_\d{6}$", job_id):
            logger.warning(f"Malicious or invalid job ID requested: '{job_id}'")
            return None

        job_dir = _jobs_root() / job_id
        job_json = job_dir / "job.json"
        if not job_json.exists():
            return None

        try:
            data = json.loads(job_json.read_text(encoding="utf-8"))
        except Exception as e:
            logger.error(f"Failed to parse job.json for '{job_id}': {e}")
            return None

        # Read live status
        status = self._read_status(job_dir)

        # Trigger validation if completed and no validation report exists
        if status == "completed":
            report_path = job_dir / "artifacts" / "validation_report.md"
            if not report_path.exists():
                try:
                    run_validation_suite(job_dir)
                except Exception as ex:
                    logger.error(f"Failed to run validation suite for '{job_id}': {ex}")

        # Scan output files
        output_files = self._scan_output(job_dir)

        # Read workspace.md
        workspace_md = ""
        ws_path = job_dir / "workspace.md"
        if ws_path.exists():
            workspace_md = ws_path.read_text(encoding="utf-8")

        return JobResponse(
            id=data["id"],
            created_at=datetime.fromisoformat(data["created_at"]),
            status=status,
            preferred_ai=data.get("preferred_ai", "codex"),
            engine_mode=data.get("engine_mode", "auto"),
            selected_engine=data.get("selected_engine"),
            quality=data.get("quality", "balanced"),
            prompt=data.get("prompt", ""),
            additional_instructions=data.get("additional_instructions", ""),
            selected_skill=data.get("selected_skill"),
            input_files=data.get("input_files", []),
            expected_outputs=data.get("expected_outputs", []),
            generated_outputs=data.get("generated_outputs", []),
            output_files=output_files,
            job_folder=str(job_dir.resolve()),
            workspace_md=workspace_md,
            pipeline_plan=data.get("pipeline_plan"),
        )

    def get_status(self, job_id: str) -> JobStatus | None:
        """Read and return the current status string for a job."""
        if not re.match(r"^job_\d{8}_\d{6}$", job_id):
            return None
        job_dir = _jobs_root() / job_id
        if not job_dir.exists():
            return None
        return self._read_status(job_dir)

    # -----------------------------------------------------------------------
    # List
    # -----------------------------------------------------------------------

    def list_jobs(self) -> list[JobSummary]:
        """Return all jobs sorted by creation time descending."""
        root = _jobs_root()
        summaries: list[JobSummary] = []

        for job_dir in sorted(root.iterdir(), reverse=True):
            if not job_dir.is_dir() or not re.match(r"^job_\d{8}_\d{6}$", job_dir.name):
                continue
            job_json = job_dir / "job.json"
            if not job_json.exists():
                continue
            try:
                data = json.loads(job_json.read_text(encoding="utf-8"))
                status = self._read_status(job_dir)
                out_dir = job_dir / "output"
                output_count = len(list(out_dir.iterdir())) if out_dir.exists() else 0
                summaries.append(
                    JobSummary(
                        id=data["id"],
                        created_at=datetime.fromisoformat(data["created_at"]),
                        status=status,
                        engine_mode=data.get("engine_mode", "auto"),
                        quality=data.get("quality", "balanced"),
                        prompt_preview=data.get("prompt", "")[:80],
                        output_count=output_count,
                    )
                )
            except Exception as e:
                logger.warning(f"Skipping unreadable job folder '{job_dir.name}': {e}")

        return summaries

    # -----------------------------------------------------------------------
    # Delete / Archive
    # -----------------------------------------------------------------------

    def delete_job(self, job_id: str) -> bool:
        """Permanently delete a job folder. Returns True if deleted, False if not found."""
        if not re.match(r"^job_\d{8}_\d{6}$", job_id):
            logger.warning(f"Malicious or invalid delete job ID requested: '{job_id}'")
            return False
        job_dir = _jobs_root() / job_id
        if not job_dir.exists():
            return False
        shutil.rmtree(job_dir)
        logger.info(f"Deleted job folder: {job_dir}")
        return True

    def open_job_folder(self, job_id: str, sub_folder: str | None = None) -> bool:
        """Open the job folder or a sub-folder natively in the OS file explorer."""
        if not re.match(r"^job_\d{8}_\d{6}$", job_id):
            logger.warning(f"Invalid job ID requested: '{job_id}'")
            return False

        target_dir = _jobs_root() / job_id
        if sub_folder:
            if sub_folder not in ("output", "artifacts", "input"):
                logger.warning(f"Invalid subfolder requested: '{sub_folder}'")
                return False
            target_dir = target_dir / sub_folder

        if not target_dir.exists():
            logger.warning(f"Target directory does not exist: {target_dir}")
            return False

        path_str = str(target_dir.resolve())
        logger.info(f"Opening native folder path: {path_str}")

        try:
            if platform.system() == "Windows":
                os.startfile(path_str)  # noqa: S606
            elif platform.system() == "Darwin":
                subprocess.run(["open", path_str], check=True)  # noqa: S603, S607
            else:
                subprocess.run(["xdg-open", path_str], check=True)  # noqa: S603, S607
            return True
        except Exception as e:
            logger.error(f"Failed to open native path '{path_str}': {e}")
            return False

    def get_job_file(self, job_id: str, file_type: str) -> str | None:
        """Read and return content of a code or log file from the job folder."""
        if not re.match(r"^job_\d{8}_\d{6}$", job_id):
            logger.warning(f"Invalid job ID for file read: '{job_id}'")
            return None

        job_dir = _jobs_root() / job_id
        if not job_dir.exists():
            return None

        if file_type == "code":
            target_file = job_dir / "artifacts" / "generated.py"
            if not target_file.exists():
                # check for any repair_attempt_*.py files
                artifacts_dir = job_dir / "artifacts"
                if artifacts_dir.exists():
                    repair_files = sorted(
                        artifacts_dir.glob("repair_attempt_*.py"),
                        key=lambda p: p.name,
                        reverse=True
                    )
                    if repair_files:
                        target_file = repair_files[0]
        elif file_type == "log":
            target_file = job_dir / "artifacts" / "execution.log"
        elif file_type == "validation":
            target_file = job_dir / "artifacts" / "validation_report.md"
        else:
            return None

        if not target_file.exists():
            return None

        try:
            return target_file.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            logger.error(f"Failed to read file '{target_file}': {e}")
            return None

    # -----------------------------------------------------------------------
    # Internal helpers
    # -----------------------------------------------------------------------

    def _read_status(self, job_dir: Path) -> JobStatus:
        """Read status.json and return the status string with retry resilience."""
        status_file = job_dir / "status.json"
        if not status_file.exists():
            return "pending"

        valid_statuses = {"pending", "running", "completed", "failed", "cancelled"}
        for attempt in range(3):
            try:
                data = json.loads(status_file.read_text(encoding="utf-8"))
                raw: str = data.get("status", "pending")
                if raw in valid_statuses:
                    return raw  # type: ignore[return-value]
                return "pending"
            except Exception as e:
                if attempt < 2:
                    time.sleep(0.05)
                else:
                    logger.warning(
                        f"Failed to read/parse status.json in "
                        f"'{job_dir.name}' after 3 attempts: {e}"
                    )
        return "pending"


    def _scan_output(self, job_dir: Path) -> list[OutputFile]:
        """Scan the output/ folder and return a list of OutputFile entries."""
        output_dir = job_dir / "output"
        if not output_dir.exists():
            return []
        files: list[OutputFile] = []
        for f in sorted(output_dir.iterdir()):
            if f.is_file() and not f.name.startswith("."):
                files.append(
                    OutputFile(
                        name=f.name,
                        path=str(f.resolve()),
                        size_bytes=f.stat().st_size,
                        extension=f.suffix.lstrip(".").lower(),
                        is_final=True,
                    )
                )
        return files


# ---------------------------------------------------------------------------
# Singleton
# ---------------------------------------------------------------------------

workspace_manager = WorkspaceManager()
