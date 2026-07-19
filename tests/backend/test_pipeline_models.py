from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.models import IntermediateArtifact, PipelinePlan, PipelineRequest


def test_default_quality_loop_matches_project_policy() -> None:
    quality_loop = default_quality_loop()

    assert quality_loop.max_iterations == 3
    assert quality_loop.score_threshold == 80
    assert quality_loop.evaluation_categories == [
        "geometry",
        "topology",
        "printability",
        "visual_quality",
        "output_completeness",
    ]


def test_default_validation_policy_enforces_print_rules() -> None:
    policy = default_validation_policy()

    assert policy.watertight_mesh is True
    assert policy.no_non_manifold is True
    assert policy.minimum_wall_thickness_mm == 0.8
    assert policy.minimum_feature_size_mm == 0.6
    assert policy.support_free_if_possible is True
    assert policy.round_sharp_edges is True
    assert policy.merge_loose_parts is True


def test_pipeline_plan_serializes_artifact_metadata() -> None:
    request = PipelineRequest(
        prompt="make a phone stand",
        additional_instructions="PLA, support free",
        requested_engine="auto",
        quality="balanced",
        selected_skill=None,
    )
    artifact = IntermediateArtifact(
        path="artifacts/engineering_spec.json",
        kind="engineering_spec",
        format="json",
        role="execution_source",
        content='{"object_type": "Phone Stand"}',
    )
    plan = PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=0.95,
        route_reason="matched CAD object keyword: phone stand",
        requested_engine=request.requested_engine,
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
        intermediate_artifacts=[artifact],
        knowledge_references=["cad_rules/phone_stand"],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=[],
    )

    payload = plan.to_job_metadata()

    assert payload["pipeline"] == "parametric_cad"
    assert payload["intermediate_artifacts"][0]["path"] == "artifacts/engineering_spec.json"
    assert "content" not in payload["intermediate_artifacts"][0]


def test_pipeline_plan_metadata_includes_cad_subtype_and_supporting_skills() -> None:
    artifact = IntermediateArtifact(
        path="artifacts/engineering_spec.json",
        kind="engineering_spec",
        format="json",
        role="execution_source",
        content='{"object_subtype": "phone_stand"}',
    )
    plan = PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=0.95,
        route_reason="matched CAD object keyword: phone stand",
        requested_engine="auto",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_phone_stand.md",
        selected_subtype="phone_stand",
        supporting_skills=["cadquery/fillet_optimizer.md"],
        intermediate_artifacts=[artifact],
        knowledge_references=["cad_phone_stand"],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=[],
    )

    payload = plan.to_job_metadata()

    assert payload["selected_subtype"] == "phone_stand"
    assert payload["supporting_skills"] == ["cadquery/fillet_optimizer.md"]
