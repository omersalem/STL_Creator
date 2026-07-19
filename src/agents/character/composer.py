"""Markdown artifact composition for organic character jobs."""

from __future__ import annotations

from src.shared.models import EnhancedPrompt


def render_enhanced_prompt_markdown(enhanced: EnhancedPrompt) -> str:
    lines = [
        "# Enhanced Character Prompt",
        "",
        "Use this artifact as the character prompt source of truth.",
        "Do not generate from `prompt.md` directly.",
        "",
        "## Rewritten Prompt",
        "",
        enhanced.rewritten_prompt,
        "",
        "## Hunyuan Prompt",
        "",
        enhanced.hunyuan_prompt,
        "",
        "## Character Profiles",
        f"- Role: {enhanced.role}",
        f"- Role modifiers: {_format_list(enhanced.role_modifiers)}",
        f"- Styles: {_format_list(enhanced.styles)}",
        f"- Use case: {enhanced.use_case}",
        f"- Pose: {enhanced.pose}",
        f"- Face: {enhanced.face_profile}",
        f"- Hair: {enhanced.hair_profile}",
        f"- Clothes: {enhanced.clothing_profile}",
        f"- Accessories: {_format_list(enhanced.accessories)}",
        "",
        "## Printability Constraints",
    ]
    lines.extend(f"- {item}" for item in enhanced.printability_constraints)
    lines.extend(["", "## Negative Constraints"])
    lines.extend(f"- {item}" for item in enhanced.negative_constraints)
    lines.extend(["", "## Assumptions"])
    lines.extend(f"- {item}" for item in enhanced.assumptions or ["None"])
    return "\n".join(lines) + "\n"


def render_hunyuan_prompt(
    enhanced: EnhancedPrompt,
    primary_skill: str,
    supporting_skills: list[str],
) -> str:
    lines = [
        "# Hunyuan3D Character Prompt",
        "",
        "Read `artifacts/enhanced_prompt.json` first.",
        "Do not use `prompt.md` as the generation prompt.",
        "Use the structured prompt below as the Hunyuan3D input.",
        "",
        f"Primary skill: `{primary_skill}`",
        f"Supporting skills: {_format_skills(supporting_skills)}",
        "",
        "## Prompt",
        "",
        enhanced.hunyuan_prompt,
        "",
        "## Required Printability Rules",
    ]
    lines.extend(f"- {item}" for item in enhanced.printability_constraints)
    lines.extend(
        [
            "",
            "## Quality Loop",
            "- Evaluate geometry, topology, printability, and visual quality.",
            "- If score is below threshold, improve the enhanced prompt and retry.",
            "- Stop after 3 total iterations.",
        ]
    )
    return "\n".join(lines) + "\n"


def render_blender_cleanup_plan(
    enhanced: EnhancedPrompt,
    supporting_skills: list[str],
) -> str:
    lines = [
        "# Blender Cleanup Plan",
        "",
        "Use this plan after Hunyuan3D creates the initial mesh.",
        "",
        "## Selected Blender Skills",
    ]
    lines.extend(f"- `{skill}`" for skill in supporting_skills)
    lines.extend(
        [
            "",
            "## Cleanup Steps",
            "- Character Builder: verify readable stylized proportions.",
            "- Hair Builder: merge hair into chunky printable masses.",
            "- Face Builder: convert tiny facial details into raised or engraved shapes.",
            "- Pose Builder: keep the character stable on an integrated base.",
            "- Boolean Cleanup: remove intersections and overlapping internal solids.",
            "- Mesh Repair: Repair holes and non-manifold regions.",
            "- Retopology: simplify noisy organic topology while preserving silhouette.",
            "- Auto Decimate: reduce excess triangles without damaging features.",
            "- Printability Checker: verify wall thickness and feature size.",
            "- STL Exporter: export a watertight STL after validation.",
            "",
            "## Merge Rules",
            "- Merge loose parts.",
            "- Attach props, hair, clothes, and accessories to body or base.",
            "- Round sharp edges before export.",
            "",
            "## Prompt Summary",
            enhanced.rewritten_prompt,
        ]
    )
    return "\n".join(lines) + "\n"


def render_printability_checklist(enhanced: EnhancedPrompt) -> str:
    lines = [
        "# Character Printability Checklist",
        "",
        "- Watertight Mesh",
        "- No Non-Manifold geometry",
        "- Minimum wall thickness: 0.8 mm",
        "- Minimum feature size: 0.6 mm",
        "- Support-free if possible",
        "- Rounded sharp edges",
        "- Automatic fillets or softened transitions",
        "- Automatic chamfers where needed",
        "- Repair intersecting meshes",
        "- Repair holes",
        "- Merge loose parts",
        "",
        "## Prompt-Specific Constraints",
    ]
    lines.extend(f"- {item}" for item in enhanced.printability_constraints)
    return "\n".join(lines) + "\n"


def _format_list(items: list[str]) -> str:
    return ", ".join(items) if items else "_None_"


def _format_skills(skills: list[str]) -> str:
    if not skills:
        return "_None_"
    return ", ".join(f"`{skill}`" for skill in skills)
