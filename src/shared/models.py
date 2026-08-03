"""Pydantic models for pipeline routing and intermediate generation plans."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

PipelineType = Literal["organic_character", "parametric_cad"]
EngineType = Literal[
    "auto", "automatic",
    "cadquery", "cadquery_only",
    "hunyuan3d", "hunyuan3d_only",
    "blender", "blender_repair_only",
]
QualityLevel = Literal["fast", "balanced", "accuracy"]


class PipelineRequest(BaseModel):
    prompt: str = Field(min_length=1)
    additional_instructions: str = ""
    requested_engine: EngineType = "auto"
    quality: QualityLevel = "balanced"
    selected_skill: str | None = None


class RouteDecision(BaseModel):
    pipeline: PipelineType
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str
    selected_engine: Literal["cadquery", "hunyuan3d", "blender"]
    generation_engine: Literal["cadquery", "hunyuan3d", "blender"] = "hunyuan3d"
    cleanup_engine: Literal["none", "blender"] = "none"
    selected_skill: str
    detected_category: str = "General Part"
    expected_workflow: list[str] = Field(default_factory=list)
    expected_pipeline: list[str] = Field(default_factory=list)
    actual_pipeline: list[str] = Field(default_factory=list)
    validation_result: str = "Pending Execution Validation"
    failover_policy: str = "If Hunyuan3D fails to start, Blender acts as emergency fallback."


class QualityLoop(BaseModel):
    max_iterations: int = Field(default=3, ge=1, le=3)
    score_threshold: int = Field(default=80, ge=1, le=100)
    evaluation_categories: list[str]


class ValidationPolicy(BaseModel):
    watertight_mesh: bool = True
    no_non_manifold: bool = True
    minimum_wall_thickness_mm: float = 0.8
    minimum_feature_size_mm: float = 0.6
    support_free_if_possible: bool = True
    round_sharp_edges: bool = True
    automatic_fillets: bool = True
    automatic_chamfers: bool = True
    repair_intersecting_meshes: bool = True
    repair_holes: bool = True
    merge_loose_parts: bool = True
    auto_recommend_blender_cleanup: bool = True
    max_poly_count: int = 500000


class IntermediateArtifact(BaseModel):
    path: str
    kind: str
    format: Literal["json", "markdown"]
    role: Literal["execution_source", "supporting_context"]
    content: str

    def to_metadata(self) -> dict[str, str]:
        return {
            "path": self.path,
            "kind": self.kind,
            "format": self.format,
            "role": self.role,
        }


class EnhancedPrompt(BaseModel):
    intent_summary: str
    rewritten_prompt: str
    hunyuan_prompt: str = ""
    role: str = "character"
    role_modifiers: list[str] = Field(default_factory=list)
    styles: list[str] = Field(default_factory=list)
    use_case: str = "figurine"
    pose: str = "stable standing pose on integrated round base"
    face_profile: str = "large friendly eyes and simple smile"
    hair_profile: str = "chunky merged printable hair masses"
    clothing_profile: str = "simplified printable outfit"
    accessories: list[str] = Field(default_factory=list)
    applied_styles: list[str] = Field(default_factory=list)
    applied_libraries: list[str] = Field(default_factory=list)
    selected_blender_skills: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    printability_constraints: list[str] = Field(default_factory=list)
    negative_constraints: list[str] = Field(default_factory=list)


class EngineeringSpec(BaseModel):
    object_type: str
    object_subtype: str = "mechanical_part"
    material: str = "PLA"
    printer_process: str = "FDM"
    units: str = "mm"
    dimensions_mm: dict[str, float | str] = Field(default_factory=dict)
    functional_requirements: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    manufacturing_notes: list[str] = Field(default_factory=list)
    cad_features: list[str] = Field(default_factory=list)
    risk_flags: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    wall_thickness_mm: float = 2.4
    minimum_feature_size_mm: float = 0.6
    fillet_mm: float = 2.0
    chamfer_mm: float = 0.5
    support_free: bool = True
    export_formats: list[str] = Field(default_factory=lambda: ["STEP", "STL"])
    validation_threshold: int = 80


class PipelinePlan(BaseModel):
    pipeline: PipelineType
    route_confidence: float = Field(ge=0.0, le=1.0)
    route_reason: str
    requested_engine: EngineType
    selected_engine: Literal["cadquery", "hunyuan3d", "blender"]
    generation_engine: Literal["cadquery", "hunyuan3d", "blender"] = "hunyuan3d"
    cleanup_engine: Literal["none", "blender"] = "none"
    selected_skill: str
    detected_category: str = "General Part"
    expected_workflow: list[str] = Field(default_factory=list)
    expected_pipeline: list[str] = Field(default_factory=list)
    actual_pipeline: list[str] = Field(default_factory=list)
    validation_result: str = "Pending Execution Validation"
    failover_policy: str = "If Hunyuan3D fails to start, Blender acts as emergency fallback."
    selected_subtype: str | None = None
    supporting_skills: list[str] = Field(default_factory=list)
    intermediate_artifacts: list[IntermediateArtifact]
    knowledge_references: list[str]
    quality_loop: QualityLoop
    validation_policy: ValidationPolicy
    warnings: list[str] = Field(default_factory=list)

    def to_job_metadata(self) -> dict[str, object]:
        data = self.model_dump(exclude={"intermediate_artifacts"})
        data["intermediate_artifacts"] = [
            artifact.to_metadata() for artifact in self.intermediate_artifacts
        ]
        return data
