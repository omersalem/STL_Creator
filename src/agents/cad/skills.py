"""CadQuery skill selection for CAD object subtypes."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

PRIMARY_SKILLS = {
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


class CadSkillSelection(BaseModel):
    primary_skill: str
    supporting_skills: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


def select_cad_skills(
    object_subtype: str,
    dimensions_mm: dict[str, float | str] | None = None,
    project_root: Path | None = None,
) -> CadSkillSelection:
    warnings: list[str] = []
    primary = PRIMARY_SKILLS.get(object_subtype)
    if primary is None:
        primary = PRIMARY_SKILLS["mechanical_part"]
        warnings.append(
            f"Unknown CAD subtype '{object_subtype}', using generic parametric part skill."
        )

    if project_root is not None and not (project_root / "skills" / primary).exists():
        warnings.append(f"Missing skill doc '{primary}', using generic parametric part skill.")
        primary = PRIMARY_SKILLS["mechanical_part"]

    dimensions = dimensions_mm or {}
    supporting: list[str] = []
    if "fillet" in dimensions:
        supporting.append("cadquery/fillet_optimizer.md")
    if "chamfer" in dimensions:
        supporting.append("cadquery/chamfer_optimizer.md")

    return CadSkillSelection(
        primary_skill=primary,
        supporting_skills=supporting,
        warnings=warnings,
    )
