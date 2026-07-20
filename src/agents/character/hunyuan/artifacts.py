"""Read and write Hunyuan adapter artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field

from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import MissingHunyuanPromptError

ENHANCED_PROMPT_ALLOWED_FIELDS = {
    "role",
    "role_modifiers",
    "styles",
    "use_case",
    "pose",
    "face_profile",
    "hair_profile",
    "clothing_profile",
    "accessories",
    "printability_constraints",
    "negative_constraints",
    "assumptions",
}


class HunyuanRequest(BaseModel):
    source_prompt_path: str = "artifacts/hunyuan_prompt.md"
    prompt: str
    output_type: str = "glb"
    seed: int = 1234
    num_inference_steps: int = 5
    guidance_scale: float = 5.0
    texture: bool = False
    enhanced_prompt: dict[str, object] = Field(default_factory=dict)


class HunyuanRunResult(BaseModel):
    mode: str
    status: str
    source_prompt_path: str = "artifacts/hunyuan_prompt.md"
    output_path: str | None = None
    content_type: str | None = None
    byte_length: int = 0
    duration_seconds: float = 0.0
    warnings: list[str] = Field(default_factory=list)


def build_hunyuan_request(job_dir: Path, config: HunyuanConfig) -> HunyuanRequest:
    prompt_path = job_dir / "artifacts" / "hunyuan_prompt.md"
    if not prompt_path.exists():
        raise MissingHunyuanPromptError("Missing artifacts/hunyuan_prompt.md")

    return HunyuanRequest(
        prompt=prompt_path.read_text(encoding="utf-8"),
        output_type=config.output_type,
        enhanced_prompt=_read_enhanced_prompt(job_dir),
    )


def write_json_artifact(path: Path, payload: BaseModel | dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(payload, BaseModel):
        content = payload.model_dump()
    else:
        content = payload
    path.write_text(
        json.dumps(content, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def _read_enhanced_prompt(job_dir: Path) -> dict[str, object]:
    path = job_dir / "artifacts" / "enhanced_prompt.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        key: value
        for key, value in data.items()
        if key in ENHANCED_PROMPT_ALLOWED_FIELDS
    }
