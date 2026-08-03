from src.shared.models import PipelineRequest
from src.shared.router import classify_request, compose_pipeline_plan


def test_routes_character_prompt_to_hunyuan3d() -> None:
    request = PipelineRequest(
        prompt="Create a cute chibi doctor graduation character figure",
        requested_engine="auto",
        quality="balanced",
    )

    decision = classify_request(request)

    assert decision.pipeline == "organic_character"
    assert decision.selected_engine == "hunyuan3d"
    assert decision.generation_engine == "hunyuan3d"
    assert decision.cleanup_engine == "none"
    assert decision.selected_skill in ("hunyuan3d/generate_chibi.md", "hunyuan3d/generate_character.md", "hunyuan3d/generate_anime.md")
    assert decision.confidence >= 0.8
    assert "Hunyuan3D" in decision.expected_workflow


def test_routes_cad_prompt_to_parametric_cad() -> None:
    request = PipelineRequest(
        prompt="Make a mechanical bracket with 20mm mounting hole",
        requested_engine="auto",
        quality="balanced",
    )

    decision = classify_request(request)

    assert decision.pipeline == "parametric_cad"
    assert decision.selected_engine == "cadquery"
    assert decision.generation_engine == "cadquery"
    assert decision.selected_skill == "cadquery/generate_bracket.md"
    assert "Mechanical Bracket" in decision.detected_category


def test_routes_engine_specials() -> None:
    specials = [
        ("Cookie cutter star shape", "cadquery", "Cookie Cutter"),
        ("Storage box for electronics", "cadquery", "Storage Box"),
        ("Mechanical bracket L-shape", "cadquery", "Mechanical Bracket"),
        ("Pipe adapter 50mm to 32mm", "cadquery", "Pipe Adapter"),
        ("Anime character girl with sword", "hunyuan3d", "Anime"),
        ("Fantasy princess statue", "hunyuan3d", "Fantasy"),
        ("Dragon figure on rock", "hunyuan3d", "Creature"),
        ("Cute animal cat figure", "hunyuan3d", "Animal"),
        ("Miniature warrior for tabletop DND", "hunyuan3d", "Miniature"),
    ]

    for prompt, expected_engine, expected_category in specials:
        decision = classify_request(
            PipelineRequest(prompt=prompt, requested_engine="auto", quality="balanced")
        )
        assert decision.selected_engine == expected_engine
        assert decision.generation_engine == expected_engine
        assert decision.detected_category == expected_category


def test_blender_never_selected_for_organic_primary_generation() -> None:
    organic_prompts = [
        "A superhero character in action pose",
        "Anime wizard girl",
        "Fantasy elf princess",
        "Tabletop DnD miniature",
        "Fire breathing dragon creature",
        "Cute cat animal figure",
        "Portrait bust of Beethoven",
        "Greek god statue",
        "Organic twisted sculpture",
    ]

    for prompt in organic_prompts:
        decision = classify_request(PipelineRequest(prompt=prompt, requested_engine="auto"))
        assert decision.selected_engine == "hunyuan3d"
        assert decision.generation_engine == "hunyuan3d"
        assert decision.cleanup_engine == "none"
        assert decision.expected_pipeline == ["Hunyuan3D", "Validation", "STL"]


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
    assert plan.generation_engine == "cadquery"


def test_manual_hunyuan3d_engine_overrides_classifier() -> None:
    request = PipelineRequest(
        prompt="A mechanical bracket",
        requested_engine="hunyuan3d_only",
        quality="balanced",
    )

    plan = compose_pipeline_plan(request)

    assert plan.requested_engine == "hunyuan3d_only"
    assert plan.selected_engine == "hunyuan3d"
    assert plan.generation_engine == "hunyuan3d"
