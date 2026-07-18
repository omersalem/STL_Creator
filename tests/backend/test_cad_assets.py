import json
from pathlib import Path

from src.agents.cad.skills import PRIMARY_SKILLS


def test_primary_skill_docs_exist() -> None:
    root = Path("skills")

    for skill in PRIMARY_SKILLS.values():
        assert (root / skill).exists(), f"Missing skill doc: {skill}"


def test_optimizer_skill_docs_exist() -> None:
    assert Path("skills/cadquery/fillet_optimizer.md").exists()
    assert Path("skills/cadquery/chamfer_optimizer.md").exists()


def test_cad_knowledge_pack_exists_for_each_subtype() -> None:
    cad_rule_dir = Path("knowledge/cad_rules")
    tags: set[str] = set()

    for path in cad_rule_dir.glob("*.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        tags.update(payload["tags"])

    for subtype in PRIMARY_SKILLS:
        assert subtype in tags, f"Missing cad_rules knowledge tag: {subtype}"


def test_cad_knowledge_packs_include_mvp_rule_sections() -> None:
    required_keys = {
        "default_assumptions",
        "cad_features",
        "printability_hazards",
        "validation_notes",
    }

    for path in Path("knowledge/cad_rules").glob("*.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if "cad" not in payload.get("tags", []):
            continue
        missing = required_keys.difference(payload)
        assert not missing, f"{path} missing keys: {sorted(missing)}"
