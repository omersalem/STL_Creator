from pathlib import Path

from src.agents.cad.skills import select_cad_skills


def test_maps_every_supported_subtype_to_primary_skill() -> None:
    expected = {
        "phone_stand": "cadquery/generate_phone_stand.md",
        "box": "cadquery/generate_box.md",
        "organizer": "cadquery/generate_organizer.md",
        "keychain": "cadquery/generate_keychain.md",
        "name_plate": "cadquery/generate_name_plate.md",
        "coin": "cadquery/generate_coin.md",
        "medal": "cadquery/generate_medal.md",
        "frame": "cadquery/generate_frame.md",
        "holder": "cadquery/generate_holder.md",
        "cookie_cutter": "cadquery/generate_cookie_cutter.md",
        "mug_base": "cadquery/generate_mug_base.md",
        "display_stand": "cadquery/generate_display_stand.md",
        "parametric_text": "cadquery/generate_parametric_text.md",
        "mechanical_part": "cadquery/generate_parametric_part.md",
    }

    for subtype, primary_skill in expected.items():
        selection = select_cad_skills(subtype)
        assert selection.primary_skill == primary_skill


def test_adds_optimizer_supporting_skills_when_relevant() -> None:
    selection = select_cad_skills(
        "phone_stand",
        {"fillet": 2.0, "chamfer": 0.5},
    )

    assert "cadquery/fillet_optimizer.md" in selection.supporting_skills
    assert "cadquery/chamfer_optimizer.md" in selection.supporting_skills


def test_unknown_subtype_falls_back_to_parametric_part() -> None:
    selection = select_cad_skills("unknown")

    assert selection.primary_skill == "cadquery/generate_parametric_part.md"
    assert selection.warnings


def test_missing_skill_file_falls_back_to_parametric_part(tmp_path: Path) -> None:
    generic = tmp_path / "skills" / "cadquery" / "generate_parametric_part.md"
    generic.parent.mkdir(parents=True)
    generic.write_text("# Generic", encoding="utf-8")

    selection = select_cad_skills("phone_stand", project_root=tmp_path)

    assert selection.primary_skill == "cadquery/generate_parametric_part.md"
    assert any("Missing skill doc" in warning for warning in selection.warnings)
