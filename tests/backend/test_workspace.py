"""Backend tests for WorkspaceManager — job CRUD, file structure, status reads."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.app.schemas.jobs import JobCreate
from backend.app.services.workspace import WorkspaceManager

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def tmp_jobs_root(tmp_path: Path) -> Path:
    """Return a temporary jobs root directory."""
    jobs_dir = tmp_path / "jobs"
    jobs_dir.mkdir()
    return jobs_dir


@pytest.fixture
def manager(tmp_jobs_root: Path) -> WorkspaceManager:
    """Return a WorkspaceManager patched to use a temp jobs directory."""
    mgr = WorkspaceManager()
    # Patch DEFAULT_JOBS_ROOT inside the workspace module
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        yield mgr  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_payload(**kwargs) -> JobCreate:  # type: ignore[return]
    defaults = {
        "prompt": "Create a flat bracket 80mm wide, 40mm tall, 6mm thick.",
        "additional_instructions": "Use 4 mounting holes at corners, diameter 5mm.",
        "engine_mode": "cadquery",
        "quality": "balanced",
        "preferred_ai": "codex",
        "image_base64": None,
    }
    defaults.update(kwargs)
    return JobCreate(**defaults)


# ---------------------------------------------------------------------------
# Tests — job creation
# ---------------------------------------------------------------------------


def test_create_job_returns_job_response(tmp_jobs_root: Path) -> None:
    """create_job() must return a JobResponse with correct metadata."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        payload = _make_payload()
        job = mgr.create_job(payload)

    assert job.id.startswith("job_")
    assert job.status == "pending"
    assert job.engine_mode == "cadquery"
    assert job.quality == "balanced"
    assert job.preferred_ai == "codex"
    assert job.prompt == payload.prompt


def test_create_job_builds_correct_folder_structure(tmp_jobs_root: Path) -> None:
    """create_job() must create all required files and sub-directories."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload())

    job_dir = Path(job.job_folder)
    assert job_dir.is_dir()

    required_files = ["workspace.md", "job.json", "status.json", "prompt.md", "additional.md"]
    for fname in required_files:
        assert (job_dir / fname).exists(), f"Missing required file: {fname}"

    required_dirs = ["input", "output", "artifacts"]
    for dname in required_dirs:
        assert (job_dir / dname).is_dir(), f"Missing required directory: {dname}"


def test_workspace_md_mentions_job_id(tmp_jobs_root: Path) -> None:
    """workspace.md must contain the job ID so AI can identify the job."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload())

    workspace_text = (Path(job.job_folder) / "workspace.md").read_text(encoding="utf-8")
    assert job.id in workspace_text
    workspace_lower = workspace_text.lower()
    assert "workspace.md" in workspace_lower or "primary entry point" in workspace_lower



def test_status_json_is_pending_on_creation(tmp_jobs_root: Path) -> None:
    """status.json must be {'status': 'pending'} immediately after creation."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload())

    status_data = json.loads(
        (Path(job.job_folder) / "status.json").read_text(encoding="utf-8")
    )
    assert status_data == {"status": "pending"}


def test_job_json_has_required_fields(tmp_jobs_root: Path) -> None:
    """job.json must contain all required metadata fields."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload())

    data = json.loads((Path(job.job_folder) / "job.json").read_text(encoding="utf-8"))
    for field in ["id", "created_at", "status", "preferred_ai", "engine_mode", "quality",
                  "prompt", "additional_instructions", "input_files", "expected_outputs"]:
        assert field in data, f"Missing field in job.json: {field}"


def test_expected_outputs_cadquery(tmp_jobs_root: Path) -> None:
    """CadQuery jobs must expect STEP and STL outputs."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload(engine_mode="cadquery"))

    assert "model.step" in job.expected_outputs
    assert "model.stl" in job.expected_outputs


def test_expected_outputs_blender(tmp_jobs_root: Path) -> None:
    """Blender jobs must expect STL and OBJ outputs."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload(engine_mode="blender"))

    assert "model.stl" in job.expected_outputs
    assert "model.obj" in job.expected_outputs


# ---------------------------------------------------------------------------
# Tests — read / list
# ---------------------------------------------------------------------------


def test_get_job_returns_correct_data(tmp_jobs_root: Path) -> None:
    """get_job() must reload a job from disk and return matching data."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        original = mgr.create_job(_make_payload())
        loaded = mgr.get_job(original.id)

    assert loaded is not None
    assert loaded.id == original.id
    assert loaded.prompt == original.prompt
    assert loaded.status == "pending"


def test_get_job_returns_none_for_missing(tmp_jobs_root: Path) -> None:
    """get_job() must return None if the job folder does not exist."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        result = mgr.get_job("job_99991231_000000")

    assert result is None


def test_list_jobs_returns_all_jobs(tmp_jobs_root: Path) -> None:
    """list_jobs() must return one summary per created job."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        import time
        mgr.create_job(_make_payload(prompt="Job one"))
        time.sleep(1)  # ensure unique timestamp IDs
        mgr.create_job(_make_payload(prompt="Job two"))
        summaries = mgr.list_jobs()

    assert len(summaries) == 2


def test_get_status_reflects_live_status_json(tmp_jobs_root: Path) -> None:
    """get_status() must return 'completed' after manually updating status.json."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload())

        # Simulate AI updating status.json
        status_path = Path(job.job_folder) / "status.json"
        status_path.write_text(json.dumps({"status": "completed"}), encoding="utf-8")

        status = mgr.get_status(job.id)

    assert status == "completed"


# ---------------------------------------------------------------------------
# Tests — delete
# ---------------------------------------------------------------------------


def test_delete_job_removes_folder(tmp_jobs_root: Path) -> None:
    """delete_job() must remove the job folder entirely from disk."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload())
        job_dir = Path(job.job_folder)
        assert job_dir.exists()

        deleted = mgr.delete_job(job.id)

    assert deleted is True
    assert not job_dir.exists()


def test_delete_job_returns_false_for_missing(tmp_jobs_root: Path) -> None:
    """delete_job() must return False if the job does not exist."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        result = mgr.delete_job("job_nonexistent_000000")

    assert result is False


def test_job_id_validation_prevents_traversal(tmp_jobs_root: Path) -> None:
    """WorkspaceManager must reject job IDs containing path traversal or malformed characters."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()

        # Traversal attempts
        assert mgr.get_job("../job_20240715_120000") is None
        assert mgr.delete_job("../../job_20240715_120000") is False
        assert mgr.get_status("..\\job_20240715_120000") is None

        # Malformed format (missing digits or letters)
        assert mgr.get_job("job_1234_56") is None
        assert mgr.get_job("job_abc12345_def678") is None
        assert mgr.get_job("not_a_job") is None


def test_open_job_folder_validates_inputs(tmp_jobs_root: Path) -> None:
    """open_job_folder() must reject malformed job IDs or invalid sub-folders."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        # Invalid job ID
        assert mgr.open_job_folder("../invalid", "output") is False
        # Invalid sub_folder
        assert mgr.open_job_folder("job_20260715_120000", "invalid_sub") is False


def test_get_job_file_reads_log_and_code(tmp_jobs_root: Path) -> None:
    """get_job_file() must read execution.log and generated.py or repair attempts."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(_make_payload())
        job_dir = Path(job.job_folder)

        # Write fake code and log files
        code_file = job_dir / "artifacts" / "generated.py"
        code_file.write_text("print('hello')", encoding="utf-8")
        log_file = job_dir / "artifacts" / "execution.log"
        log_file.write_text("log content", encoding="utf-8")

        # Read back
        assert mgr.get_job_file(job.id, "code") == "print('hello')"
        assert mgr.get_job_file(job.id, "log") == "log content"

        # Fallback to repair attempts if generated.py missing
        code_file.unlink()
        repair_file = job_dir / "artifacts" / "repair_attempt_2.py"
        repair_file.write_text("print('repair')", encoding="utf-8")
        assert mgr.get_job_file(job.id, "code") == "print('repair')"


def test_create_job_writes_pipeline_plan_for_cad(tmp_jobs_root: Path) -> None:
    """Auto-routed CAD jobs must write pipeline metadata and spec artifacts."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Phone stand for PLA, height 120 mm, support free",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    job_data = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))

    assert job_data["pipeline_plan"]["pipeline"] == "parametric_cad"
    assert (job_dir / "artifacts" / "engineering_spec.json").exists()
    assert (job_dir / "artifacts" / "cadquery_prompt.md").exists()
    assert job.pipeline_plan is not None


def test_create_job_writes_pipeline_plan_for_character(tmp_jobs_root: Path) -> None:
    """Auto-routed character jobs must write enhanced prompt artifacts."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Cute chibi doctor graduation character mug topper",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    job_data = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))

    assert job_data["pipeline_plan"]["pipeline"] == "organic_character"
    assert (job_dir / "artifacts" / "enhanced_prompt.json").exists()
    assert (job_dir / "artifacts" / "enhanced_prompt.md").exists()


def test_workspace_md_forbids_raw_prompt_execution(tmp_jobs_root: Path) -> None:
    """workspace.md must point executors to intermediate artifacts, not raw prompts."""
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Phone stand for PLA",
                engine_mode="auto",
            )
        )

    assert "Pipeline Plan" in job.workspace_md
    assert "Do not generate from `prompt.md` directly." in job.workspace_md
    assert "artifacts/engineering_spec.json" in job.workspace_md


def test_cad_job_workspace_uses_subtype_specific_skill(tmp_jobs_root: Path) -> None:
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Name plate that says Maya, 120 mm wide",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    spec = json.loads(
        (job_dir / "artifacts" / "engineering_spec.json").read_text(encoding="utf-8")
    )
    cadquery_prompt = (
        job_dir / "artifacts" / "cadquery_prompt.md"
    ).read_text(encoding="utf-8")

    assert job.selected_skill == "cadquery/generate_name_plate.md"
    assert job.pipeline_plan is not None
    assert job.pipeline_plan["selected_subtype"] == "name_plate"
    assert isinstance(job.pipeline_plan["supporting_skills"], list)
    assert spec["object_subtype"] == "name_plate"
    assert any(
        "name_plate" in reference
        for reference in job.pipeline_plan["knowledge_references"]
    )
    assert "cadquery/generate_name_plate.md" in job.workspace_md
    assert "Read `artifacts/engineering_spec.json` first" in cadquery_prompt


def test_character_job_workspace_uses_prompt_intelligence_artifacts(
    tmp_jobs_root: Path,
) -> None:
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Cute chibi doctor graduation mug topper",
                additional_instructions="polymer clay style, stable base",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    enhanced = json.loads(
        (job_dir / "artifacts" / "enhanced_prompt.json").read_text(encoding="utf-8")
    )
    hunyuan_prompt = (
        job_dir / "artifacts" / "hunyuan_prompt.md"
    ).read_text(encoding="utf-8")

    assert job.selected_skill == "blender/generate_character.md"
    assert job.pipeline_plan is not None
    assert job.pipeline_plan["selected_subtype"] == "doctor"
    assert "blender/character_builder.md" in job.pipeline_plan["supporting_skills"]
    assert enhanced["role"] == "doctor"
    assert "chibi" in enhanced["styles"]
    assert (job_dir / "artifacts" / "blender_cleanup_plan.md").exists()
    assert (job_dir / "artifacts" / "printability_checklist.md").exists()
    assert "Do not use `prompt.md` as the generation prompt." in hunyuan_prompt

