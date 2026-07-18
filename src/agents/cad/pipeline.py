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
    return PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        selected_skill=decision.selected_skill,
        intermediate_artifacts=[
            IntermediateArtifact(
                path="artifacts/engineering_spec.md",
                kind="engineering_spec",
                format="markdown",
                role="execution_source",
                content=request.prompt,
            )
        ],
        knowledge_references=[pack.id for pack in knowledge.match_tags({"cad"})],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings,
    )
