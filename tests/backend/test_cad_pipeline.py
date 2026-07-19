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


def test_cad_pipeline_selects_subtype_specific_skill() -> None:
    request = PipelineRequest(
        prompt="Name plate that says Maya, 120 mm wide",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD product keyword: name plate",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    spec_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/engineering_spec.json"
    )
    spec = json.loads(spec_artifact.content)

    assert plan.selected_skill == "cadquery/generate_name_plate.md"
    assert plan.selected_subtype == "name_plate"
    assert isinstance(plan.supporting_skills, list)
    assert spec["object_subtype"] == "name_plate"
    assert any("name_plate" in reference for reference in plan.knowledge_references)
    assert "cadquery/generate_name_plate.md" in plan.to_job_metadata()["selected_skill"]
    assert plan.to_job_metadata()["selected_subtype"] == "name_plate"
    assert plan.to_job_metadata()["supporting_skills"] == plan.supporting_skills


def test_cadquery_prompt_references_engineering_spec_not_raw_prompt() -> None:
    request = PipelineRequest(
        prompt="Pencil holder",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.75,
        reason="matched generic holder keyword",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    prompt_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/cadquery_prompt.md"
    )

    assert "Read `artifacts/engineering_spec.json` first" in prompt_artifact.content
    assert "Do not generate CadQuery directly from `prompt.md`" in prompt_artifact.content
    assert "Pencil holder" not in prompt_artifact.content


def test_missing_requested_skill_falls_back_to_subtype_skill() -> None:
    request = PipelineRequest(
        prompt="Phone stand 120 mm height",
        requested_engine="auto",
        quality="balanced",
        selected_skill="cadquery/missing_manual_skill.md",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD product keyword: phone stand",
        selected_engine="cadquery",
        selected_skill="cadquery/missing_manual_skill.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    assert plan.selected_skill == "cadquery/generate_phone_stand.md"
    assert any("Missing requested skill doc" in warning for warning in plan.warnings)
