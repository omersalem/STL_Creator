from src.agents.character.composer import (
    render_blender_cleanup_plan,
    render_enhanced_prompt_markdown,
    render_hunyuan_prompt,
    render_printability_checklist,
)
from src.agents.character.intent import analyze_character_intent
from src.agents.character.libraries import select_character_libraries
from src.agents.character.prompt import build_enhanced_prompt
from src.shared.knowledge import load_default_knowledge


def _enhanced():
    raw_prompt = "Cute chibi doctor graduation mug topper"
    intent = analyze_character_intent(raw_prompt)
    selection = select_character_libraries(intent, load_default_knowledge())
    return build_enhanced_prompt(intent, selection, raw_prompt), selection


def test_enhanced_prompt_markdown_contains_source_of_truth_instruction() -> None:
    enhanced, _selection = _enhanced()

    markdown = render_enhanced_prompt_markdown(enhanced)

    assert "Use this artifact as the character prompt source of truth." in markdown
    assert "Do not generate from `prompt.md` directly." in markdown
    assert "## Hunyuan Prompt" in markdown


def test_hunyuan_prompt_forbids_raw_prompt_source() -> None:
    enhanced, selection = _enhanced()

    markdown = render_hunyuan_prompt(enhanced, selection.primary_skill, selection.supporting_skills)

    assert "Do not use `prompt.md` as the generation prompt." in markdown
    assert "Read `artifacts/enhanced_prompt.json` first." in markdown
    assert "blender/character_builder.md" in markdown
    assert "Cute chibi doctor graduation mug topper" not in markdown


def test_cleanup_and_printability_artifacts_include_repair_rules() -> None:
    enhanced, selection = _enhanced()

    cleanup = render_blender_cleanup_plan(enhanced, selection.supporting_skills)
    checklist = render_printability_checklist(enhanced)

    assert "Repair holes" in cleanup
    assert "Merge loose parts" in cleanup
    assert "STL Exporter" in cleanup
    assert "Watertight Mesh" in checklist
    assert "No Non-Manifold" in checklist
