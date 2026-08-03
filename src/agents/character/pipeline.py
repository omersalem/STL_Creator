"""Organic character pipeline plugin."""

from __future__ import annotations

from backend.app.core.config import BASE_DIR
from src.agents.character.composer import (
    render_blender_cleanup_plan,
    render_enhanced_prompt_markdown,
    render_hunyuan_prompt,
    render_printability_checklist,
)
from src.agents.character.intent import analyze_character_intent
from src.agents.character.libraries import select_character_libraries
from src.agents.character.prompt import build_enhanced_prompt
from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine
from src.shared.models import (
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
    intent = analyze_character_intent(request.prompt, request.additional_instructions)
    selection = select_character_libraries(
        intent,
        knowledge,
        requested_skill=request.selected_skill,
        project_root=BASE_DIR,
    )
    enhanced = build_enhanced_prompt(intent, selection, request.prompt)

    return PipelinePlan(
        pipeline="organic_character",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        generation_engine=decision.generation_engine,
        cleanup_engine=decision.cleanup_engine,
        expected_pipeline=decision.expected_pipeline,
        failover_policy=decision.failover_policy,
        detected_category=decision.detected_category,
        selected_skill=selection.primary_skill,
        selected_subtype=intent.role,
        supporting_skills=selection.supporting_skills,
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
                content=render_enhanced_prompt_markdown(enhanced),
            ),
            IntermediateArtifact(
                path="artifacts/hunyuan_prompt.md",
                kind="hunyuan_prompt",
                format="markdown",
                role="execution_source",
                content=render_hunyuan_prompt(
                    enhanced,
                    selection.primary_skill,
                    selection.supporting_skills,
                ),
            ),
            IntermediateArtifact(
                path="artifacts/blender_cleanup_plan.md",
                kind="blender_cleanup_plan",
                format="markdown",
                role="supporting_context",
                content=render_blender_cleanup_plan(enhanced, selection.supporting_skills),
            ),
            IntermediateArtifact(
                path="artifacts/printability_checklist.md",
                kind="printability_checklist",
                format="markdown",
                role="supporting_context",
                content=render_printability_checklist(enhanced),
            ),
        ],
        knowledge_references=[pack.id for pack in selection.packs],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=selection.warnings,
    )
