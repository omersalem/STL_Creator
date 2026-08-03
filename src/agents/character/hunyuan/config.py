"""Configuration for Tencent Hunyuan3D 2.1 Hugging Face Space Remote API."""

from __future__ import annotations

import os
from typing import Literal, cast

from pydantic import BaseModel, Field

HunyuanMode = Literal["hf_space_remote", "dry_run", "disabled"]


class HunyuanConfig(BaseModel):
    mode: HunyuanMode = "hf_space_remote"
    provider: str = "Tencent Hunyuan3D 2.1 Hugging Face Space"
    space_url: str = "https://huggingface.co/spaces/Tencent/Hunyuan3D-2.1"
    api_url: str = "https://tencent-hunyuan3d-2-1.hf.space"
    api_token: str = ""
    timeout_seconds: int = Field(default=300, ge=1)
    retry_count: int = Field(default=3, ge=1)
    polling_interval: float = Field(default=3.0, ge=0.5)
    output_type: str = "glb"
    text_supported: bool = True


def load_hunyuan_config() -> HunyuanConfig:
    return HunyuanConfig(
        mode=_mode(os.getenv("STL_CREATOR_HUNYUAN_MODE", "hf_space_remote")),
        provider=os.getenv("STL_CREATOR_HUNYUAN_PROVIDER", "Tencent Hunyuan3D 2.1 Hugging Face Space"),
        space_url=os.getenv("STL_CREATOR_HUNYUAN_SPACE_URL", "https://huggingface.co/spaces/Tencent/Hunyuan3D-2.1"),
        api_url=os.getenv("STL_CREATOR_HUNYUAN_API_URL", "https://tencent-hunyuan3d-2-1.hf.space"),
        api_token=os.getenv("STL_CREATOR_HUNYUAN_API_TOKEN", ""),
        timeout_seconds=int(os.getenv("STL_CREATOR_HUNYUAN_TIMEOUT_SECONDS", "300")),
        retry_count=int(os.getenv("STL_CREATOR_HUNYUAN_RETRY_COUNT", "3")),
        polling_interval=float(os.getenv("STL_CREATOR_HUNYUAN_POLLING_INTERVAL", "3.0")),
        output_type=os.getenv("STL_CREATOR_HUNYUAN_OUTPUT_TYPE", "glb").lstrip("."),
        text_supported=_bool(os.getenv("STL_CREATOR_HUNYUAN_TEXT_SUPPORTED", "true")),
    )


def _mode(value: str) -> HunyuanMode:
    normalized = value.strip().lower()
    if normalized in {"hf_space_remote", "dry_run", "disabled"}:
        return cast(HunyuanMode, normalized)
    return "hf_space_remote"


def _bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}
