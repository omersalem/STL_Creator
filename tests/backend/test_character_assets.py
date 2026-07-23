import json

from backend.app.core.config import BASE_DIR
from src.agents.character.libraries import SUPPORTING_BLENDER_SKILLS

REQUIRED_KNOWLEDGE_KEYS = {
    "default_assumptions",
    "prompt_features",
    "printability_hazards",
    "blender_cleanup_notes",
    "validation_notes",
}


def test_character_blender_skill_docs_exist() -> None:
    required = ["blender/generate_character.md", *SUPPORTING_BLENDER_SKILLS]

    for skill in required:
        assert (BASE_DIR / "skills" / skill).exists(), f"Missing Blender skill doc: {skill}"


def test_character_knowledge_packs_include_mvp_sections() -> None:
    folders = ["characters", "faces", "hair", "clothes", "poses", "styles"]
    pack_paths = [
        path
        for folder in folders
        for path in sorted((BASE_DIR / "knowledge" / folder).glob("*.json"))
    ]

    assert pack_paths
    for path in pack_paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        missing = REQUIRED_KNOWLEDGE_KEYS.difference(data)
        assert not missing, f"{path} missing keys: {sorted(missing)}"


def test_required_character_knowledge_tags_exist() -> None:
    tags = set()
    for path in (BASE_DIR / "knowledge").glob("*/*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        tags.update(data.get("tags", []))

    for tag in {
        "doctor",
        "engineer",
        "teacher",
        "graduation",
        "polymer_clay",
        "chibi",
        "anime",
        "cute",
        "cartoon",
        "hair",
        "face",
        "pose",
        "clothes",
    }:
        assert tag in tags


def test_hunyuan_adapter_manifest_exists() -> None:
    manifest = BASE_DIR / "src" / "agents" / "character" / "hunyuan" / "manifest.json"
    assert manifest.exists()

    data = json.loads(manifest.read_text(encoding="utf-8"))
    assert data["id"] == "character_hunyuan_adapter"
    assert data["pipeline"] == "organic_character"
    assert data["raw_prompt_allowed"] is False
    assert data["entrypoint"] == (
        "src.agents.character.hunyuan.runner:run_hunyuan_for_job"
    )
