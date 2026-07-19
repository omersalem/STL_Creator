from src.shared.models import PipelineRequest
from src.shared.router import classify_request, compose_pipeline_plan


def test_routes_character_prompt_to_organic_character() -> None:
    request = PipelineRequest(
        prompt="Create a cute chibi doctor graduation character mug topper",
        requested_engine="auto",
        quality="balanced",
    )

    decision = classify_request(request)

    assert decision.pipeline == "organic_character"
    assert decision.selected_engine == "blender"
    assert decision.selected_skill == "blender/generate_character.md"
    assert decision.confidence >= 0.8


def test_routes_cad_prompt_to_parametric_cad() -> None:
    request = PipelineRequest(
        prompt="Make a support-free phone stand for PLA with 65 degree viewing angle",
        requested_engine="auto",
        quality="balanced",
    )

    decision = classify_request(request)

    assert decision.pipeline == "parametric_cad"
    assert decision.selected_engine == "cadquery"
    assert decision.selected_skill == "cadquery/generate_stl.md"
    assert "phone stand" in decision.reason


def test_routes_supported_cad_subtypes_to_parametric_cad() -> None:
    prompts = [
        "display stand for a small figure",
        "mug base topper",
        "parametric text saying hello",
        "challenge coin with raised rim",
    ]

    for prompt in prompts:
        decision = classify_request(
            PipelineRequest(prompt=prompt, requested_engine="auto", quality="balanced")
        )
        assert decision.pipeline == "parametric_cad"


def test_manual_cadquery_engine_overrides_classifier() -> None:
    request = PipelineRequest(
        prompt="A chibi engineer holding a wrench",
        requested_engine="cadquery",
        quality="balanced",
    )

    plan = compose_pipeline_plan(request)

    assert plan.requested_engine == "cadquery"
    assert plan.pipeline == "parametric_cad"
    assert plan.selected_engine == "cadquery"
