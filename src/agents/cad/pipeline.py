"""Parametric CAD pipeline plugin."""

from __future__ import annotations

import re

from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine, KnowledgePack
from src.shared.models import (
    EngineeringSpec,
    IntermediateArtifact,
    PipelinePlan,
    PipelineRequest,
    RouteDecision,
)


def compose_plan(
    request: PipelineRequest,
    decision: RouteDecision,
    knowledge: KnowledgeEngine,
) -> PipelinePlan:
    tags = _extract_tags(request)
    packs = knowledge.match_tags(tags.union({"cad", "fdm", "engineering"}))
    spec = _build_engineering_spec(request)

    return PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        selected_skill=decision.selected_skill,
        intermediate_artifacts=[
            IntermediateArtifact(
                path="artifacts/engineering_spec.json",
                kind="engineering_spec",
                format="json",
                role="execution_source",
                content=spec.model_dump_json(indent=2),
            ),
            IntermediateArtifact(
                path="artifacts/engineering_spec.md",
                kind="engineering_spec",
                format="markdown",
                role="execution_source",
                content=_render_spec_markdown(spec),
            ),
            IntermediateArtifact(
                path="artifacts/cadquery_prompt.md",
                kind="cadquery_prompt",
                format="markdown",
                role="execution_source",
                content=_render_cadquery_prompt(spec, packs),
            ),
        ],
        knowledge_references=[pack.id for pack in packs],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings,
    )


def _extract_tags(request: PipelineRequest) -> set[str]:
    text = f"{request.prompt} {request.additional_instructions}".lower()
    tags = {"cad"}
    for tag in ("phone stand", "box", "organizer", "keychain", "cookie cutter"):
        if tag in text:
            tags.add(tag.replace(" ", "_"))
    if "pla" in text:
        tags.add("pla")
    if "fdm" in text:
        tags.add("fdm")
    return tags


def _build_engineering_spec(request: PipelineRequest) -> EngineeringSpec:
    text = f"{request.prompt} {request.additional_instructions}".lower()
    object_type = _detect_object_type(text)
    dimensions = _extract_dimensions(text)

    return EngineeringSpec(
        object_type=object_type,
        material="PLA",
        printer_process="FDM",
        dimensions_mm=dimensions,
        functional_requirements=_functional_requirements(text),
        wall_thickness_mm=_extract_number_before(text, "mm thickness", default=2.4),
        minimum_feature_size_mm=0.6,
        fillet_mm=_extract_number_before(text, "mm fillet", default=2.0),
        chamfer_mm=0.5,
        support_free="support free" in text or "support-free" in text,
        export_formats=["STEP", "STL"],
        validation_threshold=80,
    )


def _detect_object_type(text: str) -> str:
    object_types = {
        "phone stand": "Phone Stand",
        "cookie cutter": "Cookie Cutter",
        "keychain": "Keychain",
        "name plate": "Name Plate",
        "medal": "Medal",
        "frame": "Frame",
        "holder": "Holder",
        "organizer": "Organizer",
        "box": "Box",
        "case": "Case",
    }
    for keyword, label in object_types.items():
        if keyword in text:
            return label
    return "Parametric Part"


def _extract_dimensions(text: str) -> dict[str, float | str]:
    dimensions: dict[str, float | str] = {}
    height = _extract_number_after(text, "height")
    if height is not None:
        dimensions["height"] = height
    angle = _extract_number_after(text, "angle")
    if angle is not None:
        dimensions["viewing_angle_degrees"] = angle
    return dimensions


def _functional_requirements(text: str) -> list[str]:
    requirements = ["Generate from this Engineering Specification, not from the raw prompt."]
    if "support free" in text or "support-free" in text:
        requirements.append("Design support-free for FDM printing.")
    if "phone stand" in text:
        requirements.append("Include a stable rear support and front lip.")
    return requirements


def _extract_number_after(text: str, label: str) -> float | None:
    match = re.search(rf"{label}\s+(\d+(?:\.\d+)?)", text)
    if not match:
        return None
    return float(match.group(1))


def _extract_number_before(text: str, label: str, default: float) -> float:
    match = re.search(rf"(\d+(?:\.\d+)?)\s+{re.escape(label)}", text)
    if not match:
        return default
    return float(match.group(1))


def _render_spec_markdown(spec: EngineeringSpec) -> str:
    lines = [
        "# Engineering Specification",
        "",
        "Use this specification as the source of truth. Do not generate CadQuery "
        "from `prompt.md` directly.",
        "",
        f"- Object: {spec.object_type}",
        f"- Material: {spec.material}",
        f"- Printer: {spec.printer_process}",
        f"- Wall thickness: {spec.wall_thickness_mm} mm",
        f"- Minimum feature size: {spec.minimum_feature_size_mm} mm",
        f"- Fillet: {spec.fillet_mm} mm",
        f"- Chamfer: {spec.chamfer_mm} mm",
        f"- Support free: {spec.support_free}",
        f"- Export: {', '.join(spec.export_formats)}",
        "",
        "## Functional Requirements",
    ]
    lines.extend(f"- {item}" for item in spec.functional_requirements)
    return "\n".join(lines) + "\n"


def _render_cadquery_prompt(spec: EngineeringSpec, packs: list[KnowledgePack]) -> str:
    rules = [rule for pack in packs for rule in pack.rules]
    lines = [
        "# CadQuery Prompt",
        "",
        "Generate CadQuery code only from `artifacts/engineering_spec.json` and this prompt.",
        "Do not generate CadQuery directly from the raw user prompt.",
        "",
        f"Create a parametric {spec.object_type} for "
        f"{spec.material} {spec.printer_process} printing.",
        "",
        "## Required CAD Rules",
        "- Export both STEP and STL.",
        "- Apply fillets and chamfers to reduce sharp edges.",
        "- Keep geometry watertight and manifold.",
    ]
    lines.extend(f"- {rule}" for rule in rules)
    return "\n".join(lines) + "\n"
