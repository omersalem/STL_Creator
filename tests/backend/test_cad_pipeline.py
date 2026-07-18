import json

from src.agents.cad.pipeline import compose_plan
from src.shared.knowledge import load_default_knowledge
from src.shared.models import PipelineRequest, RouteDecision


def test_cad_pipeline_writes_engineering_spec_artifacts() -> None:
    request = PipelineRequest(
        prompt="Phone stand for PLA, 120 mm height, 65 degree viewing angle",
        additional_instructions="5 mm thickness, 2 mm fillet, support free",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD object keyword: phone stand",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    paths = {artifact.path for artifact in plan.intermediate_artifacts}
    assert paths == {
        "artifacts/engineering_spec.json",
        "artifacts/engineering_spec.md",
        "artifacts/cadquery_prompt.md",
    }


def test_cad_spec_extracts_phone_stand_defaults() -> None:
    request = PipelineRequest(
        prompt="Phone stand height 120 mm viewing angle 65",
        additional_instructions="PLA FDM support free",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD object keyword: phone stand",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    spec_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/engineering_spec.json"
    )
    spec = json.loads(spec_artifact.content)

    assert spec["object_type"] == "Phone Stand"
    assert spec["material"] == "PLA"
    assert spec["printer_process"] == "FDM"
    assert spec["support_free"] is True
    assert spec["export_formats"] == ["STEP", "STL"]
