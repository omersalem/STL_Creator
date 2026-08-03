import json
from pathlib import Path

import pytest

from src.agents.character.hunyuan.artifacts import (
    ENHANCED_PROMPT_ALLOWED_FIELDS,
    build_hunyuan_request,
    write_json_artifact,
)
from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import MissingHunyuanPromptError


def _job_dir(tmp_path: Path) -> Path:
    job_dir = tmp_path / "job_20260720_120000"
    artifacts = job_dir / "artifacts"
    artifacts.mkdir(parents=True)
    (job_dir / "prompt.md").write_text("# User Prompt\n\nRAW SECRET PROMPT\n", encoding="utf-8")
    (artifacts / "hunyuan_prompt.md").write_text(
        "# Hunyuan3D Character Prompt\n\nStructured printable doctor prompt.\n",
        encoding="utf-8",
    )
    (artifacts / "enhanced_prompt.json").write_text(
        json.dumps(
            {
                "role": "doctor",
                "styles": ["chibi"],
                "use_case": "mug_topper",
                "pose": "stable pose",
                "raw_prompt": "RAW SECRET PROMPT",
                "unexpected": "do not copy",
            }
        ),
        encoding="utf-8",
    )
    return job_dir


def test_build_hunyuan_request_reads_structured_artifacts_only(tmp_path: Path) -> None:
    job_dir = _job_dir(tmp_path)

    request = build_hunyuan_request(job_dir, HunyuanConfig())

    assert request.source_prompt_path == "artifacts/hunyuan_prompt.md"
    assert "Structured printable doctor prompt." in request.prompt
    assert "RAW SECRET PROMPT" not in request.model_dump_json()
    assert "unexpected" not in request.model_dump_json()
    assert set(request.enhanced_prompt).issubset(ENHANCED_PROMPT_ALLOWED_FIELDS)


def test_build_hunyuan_request_fails_when_prompt_artifact_missing(tmp_path: Path) -> None:
    job_dir = _job_dir(tmp_path)
    (job_dir / "artifacts" / "hunyuan_prompt.md").unlink()

    with pytest.raises(MissingHunyuanPromptError):
        build_hunyuan_request(job_dir, HunyuanConfig())


def test_write_json_artifact_writes_pretty_json(tmp_path: Path) -> None:
    target = tmp_path / "artifact.json"

    write_json_artifact(target, {"status": "ok"})

    assert json.loads(target.read_text(encoding="utf-8")) == {"status": "ok"}
    assert target.read_text(encoding="utf-8").endswith("\n")
