import json
from pathlib import Path
from unittest.mock import patch

import pytest

from backend.app.schemas.jobs import JobCreate
from backend.app.services.workspace import WorkspaceManager
from src.agents.character.hunyuan.artifacts import HunyuanRequest, HunyuanRunResult
from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import HunyuanServerError, UnsupportedPipelineError
from src.agents.character.hunyuan.runner import run_hunyuan_for_job


class MeshAdapter:
    def __init__(self) -> None:
        self.reference_image: Path | None = None

    def generate(
        self,
        request: HunyuanRequest,
        config: HunyuanConfig,
        reference_image: Path | None = None,
    ) -> tuple[HunyuanRunResult, bytes | None]:
        self.reference_image = reference_image
        return (
            HunyuanRunResult(
                mode=config.mode,
                status="success",
                source_prompt_path=request.source_prompt_path,
            ),
            b"glb-bytes",
        )


class FailingAdapter:
    def generate(
        self,
        request: HunyuanRequest,
        config: HunyuanConfig,
        reference_image: Path | None = None,
    ) -> tuple[HunyuanRunResult, bytes | None]:
        raise HunyuanServerError("server unavailable")


def test_runner_writes_request_response_and_mesh_handoff(tmp_path: Path) -> None:
    job_dir = _write_job(tmp_path, input_files=["input/reference.png"])
    (job_dir / "input" / "reference.png").write_bytes(b"png")
    adapter = MeshAdapter()

    result = run_hunyuan_for_job(
        job_dir,
        HunyuanConfig(mode="hf_space_remote", api_url="http://127.0.0.1:8080", output_type="glb", text_supported=True),
        adapter=adapter,
    )

    request_data = _read_json(job_dir / "artifacts" / "hunyuan_request.json")
    response_data = _read_json(job_dir / "artifacts" / "hunyuan_response.json")
    job_data = _read_json(job_dir / "job.json")

    assert request_data["prompt"] == "Structured Hunyuan prompt"
    assert result.output_path == "artifacts/hunyuan_raw_output.glb"
    assert (job_dir / "artifacts" / "hunyuan_raw_output.glb").read_bytes() == b"glb-bytes"
    assert response_data["status"] == "success"
    assert response_data["byte_length"] == len(b"glb-bytes")
    assert job_data["generated_outputs"] == ["artifacts/hunyuan_raw_output.glb"]
    assert job_data["metadata"]["hunyuan"]["mesh_artifact"] == (
        "artifacts/hunyuan_raw_output.glb"
    )
    assert job_data["metadata"]["next_step_inputs"]["blender_cleanup_mesh"] == (
        "artifacts/hunyuan_raw_output.glb"
    )
    assert _read_json(job_dir / "status.json") == {"status": "pending"}
    assert adapter.reference_image == job_dir / "input" / "reference.png"


def test_runner_disabled_mode_skips_generation_without_failing_job(tmp_path: Path) -> None:
    job_dir = _write_job(tmp_path)

    result = run_hunyuan_for_job(
        job_dir,
        HunyuanConfig(mode="disabled"),
        adapter=FailingAdapter(),
    )

    job_data = _read_json(job_dir / "job.json")
    response_data = _read_json(job_dir / "artifacts" / "hunyuan_response.json")

    assert result.status == "skipped"
    assert response_data["mode"] == "disabled"
    assert response_data["status"] == "skipped"
    assert not (job_dir / "artifacts" / "hunyuan_raw_output.glb").exists()
    assert job_data["generated_outputs"] == []
    assert _read_json(job_dir / "status.json") == {"status": "pending"}


def test_runner_rejects_non_character_pipeline(tmp_path: Path) -> None:
    job_dir = _write_job(tmp_path, pipeline="parametric_cad")

    with pytest.raises(UnsupportedPipelineError):
        run_hunyuan_for_job(job_dir, HunyuanConfig(), adapter=MeshAdapter())


def test_runner_records_failures_and_marks_job_failed(tmp_path: Path) -> None:
    job_dir = _write_job(tmp_path)

    with pytest.raises(HunyuanServerError, match="server unavailable"):
        run_hunyuan_for_job(
            job_dir,
            HunyuanConfig(mode="hf_space_remote", api_url="http://127.0.0.1:8080", text_supported=True),
            adapter=FailingAdapter(),
        )

    error_data = _read_json(job_dir / "artifacts" / "hunyuan_error.json")
    job_data = _read_json(job_dir / "job.json")

    assert error_data["error_type"] == "HunyuanServerError"
    assert "server unavailable" in error_data["message"]
    assert _read_json(job_dir / "status.json") == {"status": "failed"}
    assert job_data["status"] == "failed"


def test_run_hunyuan_does_not_change_workspace_creation_contract(
    tmp_path: Path,
) -> None:
    jobs_root = tmp_path / "jobs"
    jobs_root.mkdir()
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", jobs_root):
        job = WorkspaceManager().create_job(
            JobCreate(
                prompt="Cute chibi doctor graduation mug topper",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)

    assert (job_dir / "artifacts" / "hunyuan_prompt.md").exists()
    assert not (job_dir / "artifacts" / "hunyuan_request.json").exists()
    assert not (job_dir / "artifacts" / "hunyuan_response.json").exists()
    assert _read_json(job_dir / "status.json") == {"status": "pending"}


def _write_job(
    tmp_path: Path,
    *,
    pipeline: str = "organic_character",
    input_files: list[str] | None = None,
) -> Path:
    job_dir = tmp_path / "job_20260720_120000"
    (job_dir / "artifacts").mkdir(parents=True)
    (job_dir / "input").mkdir()
    (job_dir / "output").mkdir()
    (job_dir / "artifacts" / "hunyuan_prompt.md").write_text(
        "Structured Hunyuan prompt",
        encoding="utf-8",
    )
    (job_dir / "job.json").write_text(
        json.dumps(
            {
                "id": "job_20260720_120000",
                "status": "pending",
                "pipeline_plan": {"pipeline": pipeline},
                "input_files": input_files or [],
                "generated_outputs": [],
                "metadata": {},
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (job_dir / "status.json").write_text(
        json.dumps({"status": "pending"}, indent=2),
        encoding="utf-8",
    )
    return job_dir


def _read_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))
