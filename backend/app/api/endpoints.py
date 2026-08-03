"""API endpoints — clean, simple, local-first.

All endpoints operate on the local filesystem.
No AI communication. No streaming. No background workers.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Path, Query, status
from loguru import logger

from backend.app.schemas.jobs import (
    JobCreate,
    JobResponse,
    JobStatusResponse,
    JobSummary,
    OutputFile,
)
from backend.app.schemas.settings import ApplicationSettings
from backend.app.services.output_scanner import output_scanner
from backend.app.services.settings_manager import settings_manager
from backend.app.services.workspace import workspace_manager

router = APIRouter()


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@router.get("/health", response_model=dict[str, str])
def get_health() -> dict[str, str]:
    """Simple API health check."""
    return {"status": "healthy", "service": "AI STL Studio"}


# ---------------------------------------------------------------------------
# Environment Readiness & Runtime Management
# ---------------------------------------------------------------------------


@router.get("/environment/status", response_model=dict[str, object])
def get_environment_status() -> dict[str, object]:
    """Retrieve environment readiness status and cached runtime state."""
    from src.shared.environment import EnvironmentManager
    mgr = EnvironmentManager()
    cached = mgr.get_cached_state()
    if cached:
        return cached
    return mgr.initialize_environment()


@router.post("/environment/initialize", response_model=dict[str, object])
def initialize_environment() -> dict[str, object]:
    """Perform full 6-step environment boot sequence and return formatted report."""
    from src.shared.environment import EnvironmentManager
    mgr = EnvironmentManager()
    return mgr.initialize_environment()


# ---------------------------------------------------------------------------
# Hunyuan3D Local Runtime Service Orchestration
# ---------------------------------------------------------------------------


@router.get("/hunyuan3d/status", response_model=dict[str, object])
def get_hunyuan3d_status() -> dict[str, object]:
    """Check Hunyuan3D API health and readiness."""
    from src.agents.character.hunyuan.startup import HunyuanStartupManager
    s = settings_manager.get_settings()
    mgr = HunyuanStartupManager(
        api_base_url=s.hunyuan3d_api_base_url,
        health_endpoint=s.hunyuan3d_health_endpoint,
        startup_command=s.hunyuan3d_startup_command,
        working_directory=s.hunyuan3d_working_directory,
        executable_path=s.hunyuan3d_executable_path,
        startup_timeout_seconds=s.hunyuan3d_startup_timeout_seconds,
        retry_interval_seconds=s.hunyuan3d_retry_interval_seconds,
        auto_start_service=s.hunyuan3d_auto_start_service,
    )
    healthy = mgr.check_health()
    return {
        "healthy": healthy,
        "apiUrl": s.hunyuan3d_api_base_url,
        "healthUrl": mgr.health_url,
        "autoStartEnabled": s.hunyuan3d_auto_start_service,
        "startupCommand": s.hunyuan3d_startup_command,
    }


@router.post("/hunyuan3d/start", response_model=dict[str, object])
def start_hunyuan3d_service() -> dict[str, object]:
    """Trigger local Hunyuan3D startup command and poll health until ready."""
    from src.agents.character.hunyuan.startup import HunyuanStartupManager
    s = settings_manager.get_settings()
    mgr = HunyuanStartupManager(
        api_base_url=s.hunyuan3d_api_base_url,
        health_endpoint=s.hunyuan3d_health_endpoint,
        startup_command=s.hunyuan3d_startup_command,
        working_directory=s.hunyuan3d_working_directory,
        executable_path=s.hunyuan3d_executable_path,
        startup_timeout_seconds=s.hunyuan3d_startup_timeout_seconds,
        retry_interval_seconds=s.hunyuan3d_retry_interval_seconds,
        auto_start_service=s.hunyuan3d_auto_start_service,
    )
    return mgr.ensure_service_running()


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------


@router.get("/settings", response_model=ApplicationSettings)
def get_settings() -> ApplicationSettings:
    """Retrieve current application settings."""
    logger.info("Retrieving application settings.")
    return settings_manager.get_settings()


@router.post("/settings", response_model=ApplicationSettings)
def update_settings(settings: ApplicationSettings) -> ApplicationSettings:
    """Persist updated application settings."""
    logger.info("Updating application settings.")
    return settings_manager.update_settings(settings)


# ---------------------------------------------------------------------------
# Jobs — CRUD
# ---------------------------------------------------------------------------


@router.post("/jobs", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate) -> JobResponse:
    """Validate input, create job folder with all required files, return job metadata.

    This endpoint NEVER contacts AI. It only prepares the job for manual AI execution.
    """
    logger.info(f"Creating job — engine: {payload.engine_mode}, quality: {payload.quality}")
    try:
        job = workspace_manager.create_job(payload)
        logger.info(f"Job created: {job.id}")
        return job
    except Exception as e:
        logger.error(f"Failed to create job: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create job: {e}",
        ) from e


@router.get("/jobs", response_model=list[JobSummary])
def list_jobs() -> list[JobSummary]:
    """Return all jobs, newest first."""
    logger.info("Listing all jobs.")
    return workspace_manager.list_jobs()


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str = Path(..., pattern=r"^job_\d{8}_\d{6}$")) -> JobResponse:
    """Return full job details, including output files."""
    logger.info(f"Fetching job '{job_id}'.")
    job = workspace_manager.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job '{job_id}' not found.",
        )
    return job


@router.delete("/jobs/{job_id}", response_model=dict[str, bool])
def delete_job(job_id: str = Path(..., pattern=r"^job_\d{8}_\d{6}$")) -> dict[str, bool]:
    """Permanently delete a job folder."""
    logger.info(f"Deleting job '{job_id}'.")
    deleted = workspace_manager.delete_job(job_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job '{job_id}' not found.",
        )
    return {"success": True}


# ---------------------------------------------------------------------------
# Job status — live read of status.json
# ---------------------------------------------------------------------------


@router.get("/jobs/{job_id}/status", response_model=JobStatusResponse)
def get_job_status(job_id: str = Path(..., pattern=r"^job_\d{8}_\d{6}$")) -> JobStatusResponse:
    """Read status.json directly from disk and return current status."""
    logger.info(f"Reading status for job '{job_id}'.")
    job_status = workspace_manager.get_status(job_id)
    if job_status is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job '{job_id}' not found.",
        )
    return JobStatusResponse(id=job_id, status=job_status)


# ---------------------------------------------------------------------------
# AI command — build the command string for clipboard copy
# ---------------------------------------------------------------------------


@router.get("/jobs/{job_id}/command", response_model=dict[str, str])
def get_ai_command(job_id: str = Path(..., pattern=r"^job_\d{8}_\d{6}$")) -> dict[str, str]:
    """Build and return the AI command string for the given job.

    The command is built from the appropriate template (codex or antigravity)
    populated with job-specific paths and metadata.
    """
    logger.info(f"Building AI command for job '{job_id}'.")
    job = workspace_manager.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job '{job_id}' not found.",
        )

    ai = job.preferred_ai

    # Skill selection hint
    if job.selected_skill:
        skill_hint = f"skills/{job.selected_skill}"
    elif job.engine_mode in ("cadquery", "cadquery_only"):
        skill_hint = "skills/cadquery/generate_stl.md"
    elif job.engine_mode in ("hunyuan3d", "hunyuan3d_only"):
        skill_hint = "skills/hunyuan3d/generate_character.md"
    elif job.engine_mode in ("blender", "blender_repair_only"):
        skill_hint = "skills/blender/mesh_repair.md"
    else:
        # automatic orchestration
        skill_hint = (
            "skills/cadquery/generate_stl.md (for mechanical) or "
            "skills/hunyuan3d/generate_character.md (for artistic/organic)"
        )

    command = _build_command(
        ai=ai,
        job_folder=job.job_folder,
        engine_mode=job.engine_mode,
        quality=job.quality,
        skill_hint=skill_hint,
    )
    return {"command": command, "ai": ai, "job_id": job_id}


def _build_command(
    ai: str,
    job_folder: str,
    engine_mode: str,
    quality: str,
    skill_hint: str,
) -> str:
    """Construct the clipboard-ready AI command string."""
    if ai == "antigravity":
        return (
            f"Use skill: {skill_hint}\n\n"
            f"Job folder: {job_folder}\n\n"
            f"1. Read workspace.md first.\n"
            f"2. Read job.json, prompt.md, additional.md.\n"
            f"3. Read all files in input/.\n"
            f"4. Engine strategy: {engine_mode}. Quality: {quality}.\n"
            f"5. Execute CadQuery (mechanical) or Hunyuan3D + Blender cleanup (artistic).\n"
            f"6. Save generated code to artifacts/generated.py.\n"
            f"7. Execute and validate mesh. If repair needed, run Blender cleanup.\n"
            f"8. Save final deliverables (STL, STEP, OBJ) to output/.\n"
            f"9. Save execution.log to artifacts/.\n"
            f"10. Update status.json: {{\"status\": \"completed\"}}"
            f" or {{\"status\": \"failed\"}}.\n"
        )
    # Codex Desktop (default)
    return (
        f"Use the skill: {skill_hint}\n\n"
        f"Open this job: {job_folder}\n\n"
        f"Steps:\n"
        f"1. Read workspace.md — this is your primary context.\n"
        f"2. Read job.json, prompt.md, additional.md.\n"
        f"3. Read every file inside input/.\n"
        f"4. Strategy mode is '{engine_mode}'. Quality is '{quality}'.\n"
        f"   - Automatic: CadQuery for mechanical/parametric; Hunyuan3D + Blender for artistic.\n"
        f"   - CadQuery Only: Always use CadQuery. Export STEP + STL.\n"
        f"   - Hunyuan3D Only: Always use Hunyuan3D. Pass to Blender for cleanup + STL.\n"
        f"   - Blender Repair Only: Run mesh cleanup, repair, and optimization on input.\n"
        f"5. Generate clean, production-quality execution scripts.\n"
        f"6. Save Python to artifacts/generated.py.\n"
        f"7. Execute & validate output. Repair up to 3 times if non-manifold or invalid.\n"
        f"8. Save all final output files to output/.\n"
        f"9. Save execution.log to artifacts/.\n"
        f"10. Update status.json to {{\"status\": \"completed\"}} on success,\n"
        f"    or {{\"status\": \"failed\"}} on permanent failure.\n"
    )


# ---------------------------------------------------------------------------
# Job outputs — scan output/ folder
# ---------------------------------------------------------------------------


@router.get("/jobs/{job_id}/outputs", response_model=list[OutputFile])
def get_job_outputs(job_id: str = Path(..., pattern=r"^job_\d{8}_\d{6}$")) -> list[OutputFile]:
    """Scan and return all files in the job's output/ folder."""
    logger.info(f"Scanning output files for job '{job_id}'.")
    job = workspace_manager.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job '{job_id}' not found.",
        )
    return job.output_files


# ---------------------------------------------------------------------------
# Generated Files page — scan ALL jobs/*/output/
# ---------------------------------------------------------------------------


@router.get("/generated-files", response_model=list[OutputFile])
def get_generated_files() -> list[OutputFile]:
    """Scan all jobs/*/output/ directories and return every generated file."""
    logger.info("Scanning all job output folders for generated files.")
    return output_scanner.scan_all()


# ---------------------------------------------------------------------------
# Native OS integrations
# ---------------------------------------------------------------------------


@router.post("/jobs/{job_id}/open", response_model=dict[str, bool])
def open_job_folder(
    job_id: str = Path(..., pattern=r"^job_\d{8}_\d{6}$"),
    sub_folder: str | None = Query(None, pattern=r"^(output|artifacts|input)$"),
) -> dict[str, bool]:
    """Open the job directory or specific sub-folder in native file explorer."""
    logger.info(f"Request to natively open folder for job '{job_id}' (sub_folder: {sub_folder}).")
    success = workspace_manager.open_job_folder(job_id, sub_folder)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job '{job_id}' not found or directory could not be opened.",
        )
    return {"success": True}


@router.get("/jobs/{job_id}/files/{file_type}", response_model=dict[str, str | None])
def get_job_file(
    job_id: str = Path(..., pattern=r"^job_\d{8}_\d{6}$"),
    file_type: str = Path(..., pattern=r"^(code|log|validation)$"),
) -> dict[str, str | None]:
    """Read the content of a code (python script) or log file from the job folder."""
    logger.info(f"Request to read {file_type} file for job '{job_id}'.")
    content = workspace_manager.get_job_file(job_id, file_type)
    if content is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Requested {file_type} file for job '{job_id}' does not exist.",
        )
    return {"content": content}

