import json

from src.agents.character.pipeline import compose_plan
from src.shared.knowledge import load_default_knowledge
from src.shared.models import PipelineRequest, RouteDecision


def test_character_pipeline_writes_enhanced_prompt_artifacts() -> None:
    request = PipelineRequest(
        prompt="Doctor graduation chibi character mug topper",
        additional_instructions="polymer clay style, stable base",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.95,
        reason="matched character role keyword: doctor",
        selected_engine="blender",
        selected_skill="blender/generate_character.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    artifact_paths = {artifact.path for artifact in plan.intermediate_artifacts}
    assert artifact_paths == {
        "artifacts/enhanced_prompt.json",
        "artifacts/enhanced_prompt.md",
        "artifacts/hunyuan_prompt.md",
        "artifacts/blender_cleanup_plan.md",
        "artifacts/printability_checklist.md",
    }
    assert plan.pipeline == "organic_character"
    assert plan.selected_engine == "blender"
    assert plan.selected_subtype == "doctor"
    assert "blender/character_builder.md" in plan.supporting_skills
    assert "character_doctor" in plan.knowledge_references


def test_character_enhanced_prompt_contains_printability_rules() -> None:
    request = PipelineRequest(
        prompt="Cute anime engineer character",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.9,
        reason="matched character role keyword: engineer",
        selected_engine="blender",
        selected_skill="blender/generate_character.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    json_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/enhanced_prompt.json"
    )
    payload = json.loads(json_artifact.content)

    assert "watertight" in " ".join(payload["printability_constraints"]).lower()
    assert "never send raw prompts" not in payload["rewritten_prompt"].lower()
    assert "Cute anime engineer character" not in payload["rewritten_prompt"]
    assert payload["role"] == "engineer"
    assert "anime" in payload["styles"]
    assert "hunyuan_prompt" in payload


def test_character_hunyuan_prompt_is_source_of_truth_not_raw_prompt() -> None:
    raw_prompt = "Cute chibi doctor graduation mug topper"
    request = PipelineRequest(
        prompt=raw_prompt,
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.95,
        reason="matched character role keyword: doctor",
        selected_engine="blender",
        selected_skill="blender/generate_character.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    hunyuan_prompt = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/hunyuan_prompt.md"
    )

    assert "Do not use `prompt.md` as the generation prompt." in hunyuan_prompt.content
    assert raw_prompt not in hunyuan_prompt.content


def test_missing_requested_blender_skill_falls_back_to_character_skill() -> None:
    request = PipelineRequest(
        prompt="Teacher character",
        requested_engine="auto",
        quality="balanced",
        selected_skill="blender/missing.md",
    )
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.85,
        reason="matched character role keyword: teacher",
        selected_engine="blender",
        selected_skill="blender/missing.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    assert plan.selected_skill == "blender/generate_character.md"
    assert any("Missing requested Blender skill" in warning for warning in plan.warnings)
