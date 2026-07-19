from pathlib import Path

from src.agents.character.intent import analyze_character_intent
from src.agents.character.libraries import SUPPORTING_BLENDER_SKILLS, select_character_libraries
from src.shared.knowledge import load_default_knowledge


def test_selects_role_style_and_printability_libraries() -> None:
    intent = analyze_character_intent("cute chibi doctor graduation mug topper")

    selection = select_character_libraries(intent, load_default_knowledge())
    references = [pack.id for pack in selection.packs]

    assert "character_doctor" in references
    assert "character_graduation" in references
    assert "style_chibi" in references
    assert "style_cute" in references
    assert "pose_stable" in references
    assert "hair_printable" in references
    assert "face_cute" in references
    assert selection.primary_skill == "blender/generate_character.md"
    assert "blender/character_builder.md" in selection.supporting_skills


def test_missing_requested_blender_skill_falls_back(tmp_path: Path) -> None:
    existing = tmp_path / "skills" / "blender" / "generate_character.md"
    existing.parent.mkdir(parents=True)
    existing.write_text("# Character", encoding="utf-8")
    for skill in SUPPORTING_BLENDER_SKILLS:
        path = tmp_path / "skills" / skill
        path.write_text("# Skill", encoding="utf-8")

    intent = analyze_character_intent("teacher character")
    selection = select_character_libraries(
        intent,
        load_default_knowledge(),
        requested_skill="blender/missing.md",
        project_root=tmp_path,
    )

    assert selection.primary_skill == "blender/generate_character.md"
    assert any("Missing requested Blender skill" in warning for warning in selection.warnings)
