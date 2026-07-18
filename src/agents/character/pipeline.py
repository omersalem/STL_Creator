"""Organic character pipeline plugin."""

from __future__ import annotations

import json

from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine, KnowledgePack
from src.shared.models import (
    EnhancedPrompt,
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
    packs = knowledge.match_tags(tags.union({"character", "printability"}))
    enhanced = _build_enhanced_prompt(request, packs)

    return PipelinePlan(
        pipeline="organic_character",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        selected_skill=decision.selected_skill,
        intermediate_artifacts=[
            IntermediateArtifact(
                path="artifacts/enhanced_prompt.json",
                kind="enhanced_prompt",
                format="json",
                role="execution_source",
                content=enhanced.model_dump_json(indent=2),
            ),
            IntermediateArtifact(
                path="artifacts/enhanced_prompt.md",
                kind="enhanced_prompt",
                format="markdown",
                role="execution_source",
                content=_render_markdown(enhanced),
            )
        ],
        knowledge_references=[pack.id for pack in packs],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings,
    )


def _extract_tags(request: PipelineRequest) -> set[str]:
    text = f"{request.prompt} {request.additional_instructions}".lower()
    known_tags = {
        "anime",
        "cartoon",
        "chibi",
        "cute",
        "doctor",
        "engineer",
        "graduation",
        "polymer",
        "teacher",
    }
    tags = {tag for tag in known_tags if tag in text}
    if "polymer clay" in text:
        tags.add("polymer_clay")
    return tags


def _build_enhanced_prompt(
    request: PipelineRequest,
    packs: list[KnowledgePack],
) -> EnhancedPrompt:
    rules = [rule for pack in packs for rule in pack.rules]
    applied_styles = [pack.name for pack in packs if pack.category == "styles"]
    applied_libraries = [pack.id for pack in packs]
    role = _detect_role(request.prompt)
    style_phrase = ", ".join(applied_styles) if applied_styles else "printable stylized"

    rewritten_prompt = (
        f"Create a {style_phrase} {role} character designed as a 3D-printable STL. "
        "Use simplified readable forms, a stable stance or base, expressive friendly face, "
        "merged accessories, softened details, and thickened fragile features suitable "
        "for FDM printing."
    )
    additional = _summarize(request.additional_instructions)
    if additional:
        rewritten_prompt += f" Additional constraints: {additional}"

    return EnhancedPrompt(
        intent_summary=_summarize(request.prompt),
        rewritten_prompt=rewritten_prompt,
        applied_styles=applied_styles,
        applied_libraries=applied_libraries,
        printability_constraints=[
            "Generate a watertight mesh.",
            "Avoid non-manifold geometry.",
            "Use minimum wall thickness of at least 0.8 mm.",
            "Thicken hair, fingers, glasses, tools, diplomas, and accessories.",
            "Merge loose parts into a single printable model unless a multi-part "
            "model is requested.",
            *rules,
        ],
        negative_constraints=[
            "No floating disconnected parts.",
            "No thin unsupported spikes.",
            "No open holes in the mesh.",
            "No raw prompt forwarding to Hunyuan3D.",
        ],
    )


def _render_markdown(enhanced: EnhancedPrompt) -> str:
    payload = json.loads(enhanced.model_dump_json())
    lines = [
        "# Enhanced Character Prompt",
        "",
        "Use this artifact as the execution prompt. Do not generate from `prompt.md` directly.",
        "",
        "## Rewritten Prompt",
        "",
        enhanced.rewritten_prompt,
        "",
        "## Printability Constraints",
    ]
    lines.extend(f"- {item}" for item in payload["printability_constraints"])
    lines.extend(["", "## Negative Constraints"])
    lines.extend(f"- {item}" for item in payload["negative_constraints"])
    return "\n".join(lines) + "\n"


def _detect_role(prompt: str) -> str:
    lowered = prompt.lower()
    for role in ("doctor", "engineer", "teacher", "graduation"):
        if role in lowered:
            return "graduation" if role == "graduation" else role
    return "character"


def _summarize(text: str) -> str:
    return " ".join(text.strip().split())
