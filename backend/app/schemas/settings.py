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

    # Hunyuan3D Service Settings
    hunyuan3d_enabled: bool = True
    hunyuan3d_executable_path: str = ""
    hunyuan3d_startup_command: str = "start_hunyuan3d.bat"
    hunyuan3d_working_directory: str = ""
    hunyuan3d_api_base_url: str = "http://127.0.0.1:8000"
    hunyuan3d_health_endpoint: str = "/health"
    hunyuan3d_startup_timeout_seconds: int = Field(default=60, ge=5, le=300)
    hunyuan3d_retry_interval_seconds: float = Field(default=2.0, ge=0.5, le=10.0)
    hunyuan3d_auto_start_service: bool = True
    hunyuan3d_auto_stop_service: bool = False

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
