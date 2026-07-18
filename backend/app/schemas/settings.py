"""Application settings schema."""

from typing import Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

EngineType = Literal["auto", "cadquery", "blender"]
QualityType = Literal["fast", "balanced", "accuracy"]
ThemeType = Literal["dark", "light", "system"]
PreferredAIType = Literal["codex", "antigravity"]


class ApplicationSettings(BaseModel):
    """Pydantic schema representing the application settings persisted on disk."""

    default_engine: EngineType = "auto"
    default_quality: QualityType = "balanced"
    preferred_ai: PreferredAIType = "codex"
    output_folder: str = ""
    theme: ThemeType = "dark"

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )
