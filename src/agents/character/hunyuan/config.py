"""Configuration for local Hunyuan3D adapter execution."""

from __future__ import annotations

import os
from typing import Literal, cast

from pydantic import BaseModel, Field

HunyuanMode = Literal["dry_run", "api_server", "disabled"]


class HunyuanConfig(BaseModel):
    mode: HunyuanMode = "dry_run"
    api_url: str = "http://127.0.0.1:8080"
    timeout_seconds: int = Field(default=600, ge=1)
    output_type: str = "glb"
    text_supported: bool = False


def load_hunyuan_config() -> HunyuanConfig:
    return HunyuanConfig(
        mode=_mode(os.getenv("STL_CREATOR_HUNYUAN_MODE", "dry_run")),
        api_url=os.getenv("STL_CREATOR_HUNYUAN_API_URL", "http://127.0.0.1:8080"),
        timeout_seconds=int(os.getenv("STL_CREATOR_HUNYUAN_TIMEOUT_SECONDS", "600")),
        output_type=os.getenv("STL_CREATOR_HUNYUAN_OUTPUT_TYPE", "glb").lstrip("."),
        text_supported=_bool(os.getenv("STL_CREATOR_HUNYUAN_TEXT_SUPPORTED", "false")),
    )


def _mode(value: str) -> HunyuanMode:
    normalized = value.strip().lower()
    if normalized in {"dry_run", "api_server", "disabled"}:
        return cast(HunyuanMode, normalized)
    return "dry_run"


def _bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}
