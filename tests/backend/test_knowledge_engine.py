from pathlib import Path

from src.shared.knowledge import KnowledgeEngine, load_default_knowledge


def test_knowledge_engine_loads_json_packs(tmp_path: Path) -> None:
    pack_dir = tmp_path / "styles"
    pack_dir.mkdir()
    (pack_dir / "cute.json").write_text(
        """
        {
          "id": "cute_style",
          "name": "Cute Style",
          "category": "styles",
          "tags": ["cute", "character"],
          "description": "Rounded friendly forms.",
          "rules": ["Use soft proportions."]
        }
        """,
        encoding="utf-8",
    )

    engine = KnowledgeEngine(tmp_path)

    packs = engine.by_category("styles")
    assert len(packs) == 1
    assert packs[0].id == "cute_style"
    assert packs[0].rules == ["Use soft proportions."]


def test_knowledge_engine_matches_tags() -> None:
    engine = load_default_knowledge()

    matches = engine.match_tags({"chibi", "doctor"})
    ids = {pack.id for pack in matches}

    assert "style_chibi" in ids
    assert "character_doctor" in ids


def test_knowledge_engine_ignores_invalid_json(tmp_path: Path) -> None:
    pack_dir = tmp_path / "styles"
    pack_dir.mkdir()
    (pack_dir / "broken.json").write_text("{", encoding="utf-8")

    engine = KnowledgeEngine(tmp_path)

    assert engine.all_packs() == []
    assert engine.warnings
