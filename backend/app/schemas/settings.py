"""Application settings schema."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

GenerationStrategyType = Literal[
    "automatic",
    "cadquery_only",
    "hunyuan3d_only",
    "blender_repair_only",
]
EngineType = Literal[
    "auto", "automatic",
    "cadquery", "cadquery_only",
    "hunyuan3d", "hunyuan3d_only",
    "blender", "blender_repair_only",
]
QualityType = Literal["fast", "balanced", "accuracy"]
ThemeType = Literal["dark", "light", "system"]
PreferredAIType = Literal["codex", "antigravity"]


class ApplicationSettings(BaseModel):
    """Pydantic schema representing the application settings persisted on disk."""

    generation_strategy: GenerationStrategyType = "automatic"
    default_engine: EngineType = "automatic"
    default_quality: QualityType = "balanced"
    preferred_ai: PreferredAIType = "codex"
    output_folder: str = ""
    theme: ThemeType = "dark"

    # Tencent Hunyuan3D 2.1 Remote Hugging Face Space API Settings
    hunyuan3d_enabled: bool = True
    hunyuan3d_provider: str = "Tencent Hunyuan3D 2.1 Hugging Face Space"
    hunyuan3d_space_url: str = "https://huggingface.co/spaces/Tencent/Hunyuan3D-2.1"
    hunyuan3d_api_base_url: str = "https://tencent-hunyuan3d-2-1.hf.space"
    hunyuan3d_api_token: str = ""
    hunyuan3d_request_timeout: int = Field(default=300, ge=30, le=1200)
    hunyuan3d_retry_count: int = Field(default=3, ge=1, le=10)
    hunyuan3d_polling_interval: float = Field(default=3.0, ge=1.0, le=15.0)
    hunyuan3d_max_job_duration: int = Field(default=600, ge=60, le=3600)
    hunyuan3d_concurrent_requests: int = Field(default=1, ge=1, le=5)

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
