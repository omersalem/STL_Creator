from pathlib import Path

from backend.app.core.config import BASE_DIR

HUNYUAN3D_SKILL_FILES = [
    "SYSTEM.md",
    "generate_character.md",
    "generate_animal.md",
    "generate_creature.md",
    "generate_statue.md",
    "generate_bust.md",
    "generate_miniature.md",
    "generate_chibi.md",
    "generate_anime.md",
    "generate_prop.md",
    "image_to_3d.md",
    "text_to_3d.md",
    "repair_prompt.md",
    "quality_rules.md",
]


def test_hunyuan3d_skills_exist() -> None:
    hunyuan_dir = BASE_DIR / "skills" / "hunyuan3d"
    assert hunyuan_dir.exists() and hunyuan_dir.is_dir()

    for skill_file in HUNYUAN3D_SKILL_FILES:
        path = hunyuan_dir / skill_file
        assert path.exists(), f"Missing Hunyuan3D skill file: {skill_file}"
        assert path.read_text(encoding="utf-8").strip(), f"Empty Hunyuan3D skill file: {skill_file}"
