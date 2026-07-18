"""Markdown artifact composition for CAD jobs."""

from __future__ import annotations

from src.shared.models import EngineeringSpec


def render_engineering_spec_markdown(spec: EngineeringSpec) -> str:
    lines = [
        "# Engineering Specification",
        "",
        "Use this specification as the source of truth.",
        "Do not generate CadQuery from `prompt.md` directly.",
        "",
        f"- Object: {spec.object_type}",
        f"- Object subtype: {spec.object_subtype}",
        f"- Material: {spec.material}",
        f"- Printer: {spec.printer_process}",
        f"- Units: {spec.units}",
        f"- Wall thickness: {spec.wall_thickness_mm} mm",
        f"- Minimum feature size: {spec.minimum_feature_size_mm} mm",
        f"- Fillet: {spec.fillet_mm} mm",
        f"- Chamfer: {spec.chamfer_mm} mm",
        f"- Support free: {spec.support_free}",
        f"- Export: {', '.join(spec.export_formats)}",
        "",
        "## Dimensions",
    ]
    lines.extend(f"- {key}: {value}" for key, value in spec.dimensions_mm.items())
    lines.extend(["", "## CAD Features"])
    lines.extend(f"- {feature}" for feature in spec.cad_features)
    lines.extend(["", "## Assumptions"])
    lines.extend(f"- {assumption}" for assumption in spec.assumptions or ["None"])
    lines.extend(["", "## Risk Flags"])
    lines.extend(f"- {risk}" for risk in spec.risk_flags)
    return "\n".join(lines) + "\n"


def render_cadquery_prompt(
    spec: EngineeringSpec,
    primary_skill: str,
    supporting_skills: list[str],
    knowledge_rules: list[str],
) -> str:
    lines = [
        "# CadQuery Prompt",
        "",
        "Read `artifacts/engineering_spec.json` first.",
        "Do not generate CadQuery directly from `prompt.md`.",
        "Generate CadQuery from the Engineering Specification only.",
        "",
        f"Primary skill: `{primary_skill}`",
        f"Supporting skills: {_format_skills(supporting_skills)}",
        "",
        "## Modeling Target",
        f"Create a parametric {spec.object_type} (`{spec.object_subtype}`).",
        "",
        "## Engineering Specification Summary",
        f"- Material: {spec.material}",
        f"- Printer/process: {spec.printer_process}",
        f"- Units: {spec.units}",
        f"- Wall thickness: {spec.wall_thickness_mm} mm",
        f"- Minimum feature size: {spec.minimum_feature_size_mm} mm",
        f"- Fillet: {spec.fillet_mm} mm",
        f"- Chamfer: {spec.chamfer_mm} mm",
        f"- Support free: {spec.support_free}",
        f"- Validation threshold: {spec.validation_threshold}",
        "",
        "## Dimensions",
    ]
    lines.extend(f"- {key}: {value}" for key, value in spec.dimensions_mm.items())
    lines.extend(["", "## Constraints"])
    lines.extend(f"- {constraint}" for constraint in spec.constraints)
    lines.extend(["", "## Manufacturing Notes"])
    lines.extend(f"- {note}" for note in spec.manufacturing_notes)
    lines.extend(["", "## Assumptions"])
    lines.extend(f"- {assumption}" for assumption in spec.assumptions or ["None"])
    lines.extend(["", "## Risk Flags"])
    lines.extend(f"- {risk}" for risk in spec.risk_flags)
    lines.extend(["", "## Required CAD Features"])
    lines.extend(f"- {feature}" for feature in spec.cad_features)
    lines.extend(
        [
            "",
            "## Printability Checklist",
            "- Keep geometry watertight and manifold.",
            "- Respect minimum wall thickness and feature size.",
            "- Round sharp load-bearing edges.",
            "- Design support-free when feasible.",
            "",
            "## Knowledge Rules",
        ]
    )
    lines.extend(f"- {rule}" for rule in knowledge_rules)
    lines.extend(
        [
            "",
            "## Export Requirements",
            "- Export both STEP and STL.",
            "- Save final deliverables only in `output/`.",
            "- Save generated Python and logs in `artifacts/`.",
            "",
            "## Quality Loop",
            "- Validate geometry, topology, printability, visual quality, and output completeness.",
            "- If score is below threshold, improve the Engineering Specification and retry.",
            "- Stop after 3 total iterations.",
        ]
    )
    return "\n".join(lines) + "\n"


def _format_skills(skills: list[str]) -> str:
    if not skills:
        return "_None_"
    return ", ".join(f"`{skill}`" for skill in skills)
