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
    assert "artifacts/enhanced_prompt.json" in artifact_paths
    assert "artifacts/enhanced_prompt.md" in artifact_paths
    assert plan.pipeline == "organic_character"
    assert plan.selected_engine == "blender"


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
