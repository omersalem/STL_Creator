"""Pydantic schemas for Job creation, response, and status."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

# ------------------------------------------------------------------
# Type aliases
# ------------------------------------------------------------------

EngineMode = Literal[
    "auto", "automatic",
    "cadquery", "cadquery_only",
    "hunyuan3d", "hunyuan3d_only",
    "blender", "blender_repair_only",
]
QualityLevel = Literal["fast", "balanced", "accuracy"]
JobStatus = Literal["pending", "running", "completed", "failed", "cancelled"]
PreferredAI = Literal["codex", "antigravity"]

_CamelConfig = ConfigDict(
    alias_generator=to_camel,
    populate_by_name=True,
    from_attributes=True,
)


# ------------------------------------------------------------------
# Request body — sent by frontend when clicking "Generate STL"
# ------------------------------------------------------------------


class JobCreate(BaseModel):
    """Payload to create a new Job."""

    prompt: str = Field(
        ..., min_length=1, max_length=50000, description="Main user prompt."
    )
    additional_instructions: str = Field(
        default="", max_length=50000, description="Optional engineering instructions."
    )
    engine_mode: EngineMode = Field(default="auto", description="Engine selection mode.")
    quality: QualityLevel = Field(default="balanced", description="Generation quality level.")
    preferred_ai: PreferredAI = Field(
        default="codex", description="Which AI desktop will execute the job."
    )
    image_base64: str | None = Field(
        default=None, max_length=15000000, description="Base64-encoded uploaded image (optional)."
    )
    selected_skill: str | None = Field(
        default=None,
        max_length=256,
        description="Relative skill path routed by the frontend, e.g. cadquery/generate_bracket.md.",  # noqa: E501
    )

    model_config = _CamelConfig


# ------------------------------------------------------------------
# Output file representation
# ------------------------------------------------------------------


class OutputFile(BaseModel):
    """A single file found inside a job's output/ folder."""

    name: str
    path: str
    size_bytes: int
    extension: str  # stl, step, obj, blend, png, py …
    is_final: bool = True  # always True for output/ files

    model_config = _CamelConfig


# ------------------------------------------------------------------
# Job summary (used in list views)
# ------------------------------------------------------------------


class JobSummary(BaseModel):
    """Lightweight job representation for list and sidebar views."""

    id: str
    created_at: datetime
    status: JobStatus
    engine_mode: EngineMode
    quality: QualityLevel
    prompt_preview: str = Field(description="First 80 chars of the prompt.")
    output_count: int = Field(default=0, description="Number of files in output/.")

    model_config = _CamelConfig


# ------------------------------------------------------------------
# Full job response
# ------------------------------------------------------------------


class JobResponse(BaseModel):
    """Complete job metadata returned by the API."""

    id: str
    created_at: datetime
    status: JobStatus
    preferred_ai: PreferredAI
    engine_mode: EngineMode
    selected_engine: EngineMode | None = None
    quality: QualityLevel
    prompt: str
    additional_instructions: str
    selected_skill: str | None = Field(
        default=None,
        description=(
            "Skill file path from the Smart Skill Router, e.g. cadquery/generate_bracket.md."
        ),
    )
    input_files: list[str] = Field(default_factory=list)
    expected_outputs: list[str] = Field(default_factory=list)
    generated_outputs: list[str] = Field(default_factory=list)
    output_files: list[OutputFile] = Field(default_factory=list)
    job_folder: str = Field(description="Absolute path to the job folder.")
    workspace_md: str = Field(default="", description="Contents of workspace.md.")
    pipeline_plan: dict[str, object] | None = Field(
        default=None,
        description=(
            "Pipeline routing, intermediate artifacts, knowledge references, "
            "and validation policy."
        ),
    )

    model_config = _CamelConfig


# ------------------------------------------------------------------
# Status-only response
# ------------------------------------------------------------------


class JobStatusResponse(BaseModel):
    """Minimal status payload, returned by the /status endpoint."""

    id: str
    status: JobStatus

    model_config = _CamelConfig
