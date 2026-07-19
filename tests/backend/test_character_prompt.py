from src.agents.character.intent import analyze_character_intent
from src.agents.character.libraries import select_character_libraries
from src.agents.character.prompt import build_enhanced_prompt
from src.shared.knowledge import load_default_knowledge
from src.shared.models import EnhancedPrompt


def test_enhanced_prompt_supports_character_mvp_fields() -> None:
    prompt = EnhancedPrompt(
        intent_summary="doctor chibi mug topper",
        rewritten_prompt="Create a printable chibi doctor character.",
        hunyuan_prompt="Stylized chibi doctor figure with stable base.",
        role="doctor",
        role_modifiers=["graduation"],
        styles=["chibi", "cute"],
        use_case="mug_topper",
        pose="stable standing pose on integrated round base",
        face_profile="large friendly eyes and simple smile",
        hair_profile="chunky merged hair locks",
        clothing_profile="simplified lab coat",
        accessories=["stethoscope"],
        applied_styles=["Chibi Style", "Cute Style"],
        applied_libraries=["character_doctor", "style_chibi"],
        selected_blender_skills=["blender/character_builder.md"],
        assumptions=["No exact dimensions provided; use figurine-safe defaults."],
        printability_constraints=["Generate a watertight mesh."],
        negative_constraints=["No raw prompt forwarding to Hunyuan3D."],
    )

    assert prompt.role == "doctor"
    assert prompt.hunyuan_prompt.startswith("Stylized chibi doctor")
    assert prompt.selected_blender_skills == ["blender/character_builder.md"]


def test_build_enhanced_prompt_rewrites_raw_prompt_for_hunyuan() -> None:
    raw_prompt = "Cute chibi doctor graduation mug topper"
    intent = analyze_character_intent(raw_prompt)
    selection = select_character_libraries(intent, load_default_knowledge())

    enhanced = build_enhanced_prompt(intent, selection, raw_prompt)

    assert raw_prompt not in enhanced.rewritten_prompt
    assert raw_prompt not in enhanced.hunyuan_prompt
    assert enhanced.role == "doctor"
    assert "graduation" in enhanced.role_modifiers
    assert "chibi" in enhanced.styles
    assert enhanced.use_case == "mug_topper"
    assert "watertight" in " ".join(enhanced.printability_constraints).lower()
    assert "stable base" in enhanced.hunyuan_prompt.lower()
    assert "blender/character_builder.md" in enhanced.selected_blender_skills
