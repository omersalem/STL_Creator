"""Run Hunyuan3D generation for organic character job folders."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from src.agents.character.hunyuan.adapter import (
    ApiServerHunyuanAdapter,
    DryRunHunyuanAdapter,
    HunyuanAdapter,
)
from src.agents.character.hunyuan.artifacts import (
    HunyuanRunResult,
    build_hunyuan_request,
    write_json_artifact,
)
from src.agents.character.hunyuan.config import HunyuanConfig, load_hunyuan_config
from src.agents.character.hunyuan.errors import UnsupportedPipelineError

JsonData = dict[str, Any]


def run_hunyuan_for_job(
    job_dir: Path,
    config: HunyuanConfig | None = None,
    adapter: HunyuanAdapter | None = None,
) -> HunyuanRunResult:
    """Generate a raw Hunyuan mesh artifact for an organic character job."""
    resolved_config = config or load_hunyuan_config()
    job_data = _read_json(job_dir / "job.json")
    _validate_character_job(job_data)

    request = build_hunyuan_request(job_dir, resolved_config)
    write_json_artifact(job_dir / "artifacts" / "hunyuan_request.json", request)

    previous_status = _read_status(job_dir)
    if resolved_config.mode == "disabled":
        result = HunyuanRunResult(
            mode="disabled",
            status="skipped",
            source_prompt_path=request.source_prompt_path,
            warnings=["Hunyuan3D generation is disabled by configuration."],
        )
        write_json_artifact(job_dir / "artifacts" / "hunyuan_response.json", result)
        _set_status(job_dir, previous_status)
        return result

    selected_adapter = adapter or _adapter_for_mode(resolved_config)
    _set_status(job_dir, "running")
    try:
        result, mesh = selected_adapter.generate(
            request,
            resolved_config,
            reference_image=_reference_image(job_dir, job_data),
        )
        if mesh is not None:
            result = _write_mesh_result(job_dir, resolved_config, result, mesh)
            job_data = _read_json(job_dir / "job.json")
            _record_mesh_handoff(job_dir, job_data, cast(str, result.output_path))
        write_json_artifact(job_dir / "artifacts" / "hunyuan_response.json", result)
        _set_status(job_dir, previous_status)
        return result
    except Exception as exc:
        write_json_artifact(
            job_dir / "artifacts" / "hunyuan_error.json",
            {
                "error_type": type(exc).__name__,
                "message": str(exc),
            },
        )
        _set_status(job_dir, "failed")
        raise


def _adapter_for_mode(config: HunyuanConfig) -> HunyuanAdapter:
    from src.agents.character.hunyuan.hf_adapter import HuggingFaceHunyuan3D21Adapter
    if config.mode == "hf_space_remote":
        return HuggingFaceHunyuan3D21Adapter()
    return DryRunHunyuanAdapter()


def _validate_character_job(job_data: JsonData) -> None:
    plan = job_data.get("pipeline_plan", {})
    if not isinstance(plan, dict) or plan.get("pipeline") != "organic_character":
        raise UnsupportedPipelineError(
            "Hunyuan3D runner only supports organic_character jobs."
        )


def _write_mesh_result(
    job_dir: Path,
    config: HunyuanConfig,
    result: HunyuanRunResult,
    mesh: bytes,
) -> HunyuanRunResult:
    artifact_path = f"artifacts/hunyuan_raw_output.{config.output_type}"
    absolute_path = job_dir / artifact_path
    absolute_path.parent.mkdir(parents=True, exist_ok=True)
    absolute_path.write_bytes(mesh)
    return result.model_copy(
        update={
            "output_path": artifact_path,
            "byte_length": len(mesh),
        }
    )


def _record_mesh_handoff(job_dir: Path, job_data: JsonData, artifact_path: str) -> None:
    outputs = job_data.setdefault("generated_outputs", [])
    if isinstance(outputs, list) and artifact_path not in outputs:
        outputs.append(artifact_path)

    metadata = _dict_field(job_data, "metadata")
    hunyuan_metadata = _dict_field(metadata, "hunyuan")
    hunyuan_metadata["mesh_artifact"] = artifact_path

    next_step_inputs = _dict_field(metadata, "next_step_inputs")
    next_step_inputs["blender_cleanup_mesh"] = artifact_path

    _write_json(job_dir / "job.json", job_data)


def _reference_image(job_dir: Path, job_data: JsonData) -> Path | None:
    input_files = job_data.get("input_files", [])
    if isinstance(input_files, list):
        for raw_path in input_files:
            if isinstance(raw_path, str):
                candidate = job_dir / raw_path
                if candidate.exists() and candidate.suffix.lower() in {
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".webp",
                }:
                    return candidate

    fallback = job_dir / "input" / "reference.png"
    if fallback.exists():
        return fallback
    return None


def _set_status(job_dir: Path, status: str) -> None:
    _write_json(job_dir / "status.json", {"status": status})
    job_data = _read_json(job_dir / "job.json")
    job_data["status"] = status
    _write_json(job_dir / "job.json", job_data)


def _read_status(job_dir: Path) -> str:
    status_data = _read_json(job_dir / "status.json")
    status = status_data.get("status", "pending")
    if isinstance(status, str):
        return status
    return "pending"


def _dict_field(data: JsonData, key: str) -> JsonData:
    value = data.setdefault(key, {})
    if isinstance(value, dict):
        return value
    replacement: JsonData = {}
    data[key] = replacement
    return replacement


def _read_json(path: Path) -> JsonData:
    return cast(JsonData, json.loads(path.read_text(encoding="utf-8")))


def _write_json(path: Path, data: JsonData) -> None:
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
