"""Parametric CAD pipeline plugin."""

from __future__ import annotations

from backend.app.core.config import BASE_DIR
from src.agents.cad.composer import (
    render_cadquery_prompt,
    render_engineering_spec_markdown,
)
from src.agents.cad.intent import CadIntent, analyze_cad_intent
from src.agents.cad.skills import select_cad_skills
from src.agents.cad.spec import build_engineering_spec
from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine, KnowledgePack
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
    intent = analyze_cad_intent(request.prompt, request.additional_instructions)
    spec = build_engineering_spec(intent)
    skills = select_cad_skills(intent.object_subtype, spec.dimensions_mm, BASE_DIR)
    packs = _match_cad_knowledge(knowledge, intent)
    rules = [rule for pack in packs for rule in pack.rules]
    selected_skill, manual_skill_warnings = _select_skill(request, skills.primary_skill)

    return PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        generation_engine=decision.generation_engine,
        cleanup_engine=decision.cleanup_engine,
        expected_pipeline=decision.expected_pipeline,
        failover_policy=decision.failover_policy,
        detected_category=decision.detected_category,
        selected_skill=selected_skill,
        selected_subtype=intent.object_subtype,
        supporting_skills=skills.supporting_skills,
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
                content=render_engineering_spec_markdown(spec),
            ),
            IntermediateArtifact(
                path="artifacts/cadquery_prompt.md",
                kind="cadquery_prompt",
                format="markdown",
                role="execution_source",
                content=render_cadquery_prompt(
                    spec,
                    selected_skill,
                    skills.supporting_skills,
                    rules,
                ),
            ),
        ],
        knowledge_references=[pack.id for pack in packs],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings + skills.warnings + manual_skill_warnings,
    )


def _select_skill(request: PipelineRequest, primary_skill: str) -> tuple[str, list[str]]:
    if request.selected_skill is None:
        return primary_skill, []

    requested_skill_path = BASE_DIR / "skills" / request.selected_skill
    if requested_skill_path.exists():
        return request.selected_skill, []

    return (
        primary_skill,
        [
            f"Missing requested skill doc: {request.selected_skill}; "
            f"using {primary_skill}."
        ],
    )


def _match_cad_knowledge(
    knowledge: KnowledgeEngine,
    intent: CadIntent,
) -> list[KnowledgePack]:
    material_tag = intent.material.lower()
    process_tag = intent.printer_process.lower()
    shared_categories = {
        "engineering",
        "manufacturing",
        "materials",
        "printing_rules",
        "prompt_templates",
    }
    shared_tags = {material_tag, process_tag, "cadquery", "printability", "support_free"}
    packs: list[KnowledgePack] = []

    for pack in knowledge.all_packs():
        tags = {tag.lower() for tag in pack.tags}
        if (
            (pack.category == "cad_rules" and intent.object_subtype in tags)
            or (
                pack.category in shared_categories
                and bool(tags.intersection(shared_tags))
            )
        ):
            packs.append(pack)

    return packs
