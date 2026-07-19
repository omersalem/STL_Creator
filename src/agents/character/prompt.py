"""Structured prompt intelligence for character generation."""

from __future__ import annotations

from src.agents.character.intent import CharacterIntent
from src.agents.character.libraries import CharacterLibrarySelection
from src.shared.models import EnhancedPrompt


def build_enhanced_prompt(
    intent: CharacterIntent,
    selection: CharacterLibrarySelection,
    raw_prompt: str,
) -> EnhancedPrompt:
    rules = [rule for pack in selection.packs for rule in pack.rules]
    applied_styles = [pack.name for pack in selection.packs if pack.category == "styles"]
    style_phrase = ", ".join(_style_labels(intent.styles)) or "cute cartoon"
    role_phrase = _role_phrase(intent)
    accessory_phrase = _accessory_phrase(intent.accessories)

    rewritten_prompt = (
        f"Create a printable {style_phrase} {role_phrase} for {intent.use_case}. "
        f"Use {intent.pose}, {intent.face_profile}, {intent.hair_profile}, and "
        f"{intent.clothing_profile}. {accessory_phrase} Design as a single watertight "
        "STL-ready character with softened details and sturdy printable proportions."
    )
    hunyuan_prompt = _improve_hunyuan_prompt(
        f"Printable {style_phrase} {role_phrase}; {intent.pose}; "
        f"{intent.face_profile}; {intent.hair_profile}; {intent.clothing_profile}; "
        f"{accessory_phrase} integrated stable base, watertight mesh, rounded features, "
        "merged accessories, clean silhouette for FDM STL export."
    )

    return EnhancedPrompt(
        intent_summary=_summarize_intent(intent),
        rewritten_prompt=rewritten_prompt,
        hunyuan_prompt=hunyuan_prompt,
        role=intent.role,
        role_modifiers=intent.role_modifiers,
        styles=intent.styles,
        use_case=intent.use_case,
        pose=intent.pose,
        face_profile=intent.face_profile,
        hair_profile=intent.hair_profile,
        clothing_profile=intent.clothing_profile,
        accessories=intent.accessories,
        applied_styles=applied_styles,
        applied_libraries=[pack.id for pack in selection.packs],
        selected_blender_skills=selection.supporting_skills,
        assumptions=[*intent.assumptions, _raw_prompt_assumption(raw_prompt)],
        printability_constraints=[
            "Generate a watertight mesh.",
            "Avoid non-manifold geometry.",
            "Use minimum wall thickness of at least 0.8 mm.",
            "Use minimum feature size of at least 0.6 mm.",
            "Use support-free posture and integrated base when possible.",
            "Round sharp edges and soften fragile tips.",
            "Repair intersecting meshes and holes during cleanup.",
            "Merge loose parts and accessories into printable solids.",
            *rules,
        ],
        negative_constraints=[
            "No floating disconnected parts.",
            "No thin unsupported spikes.",
            "No open holes in the mesh.",
            "No raw prompt forwarding to Hunyuan3D.",
        ],
    )


def _style_labels(styles: list[str]) -> list[str]:
    return [style.replace("_", " ") for style in styles]


def _role_phrase(intent: CharacterIntent) -> str:
    modifiers = " ".join(intent.role_modifiers)
    return f"{modifiers} {intent.role} character".strip()


def _accessory_phrase(accessories: list[str]) -> str:
    if not accessories:
        return "Use merged accessories selected from the detected character role."
    return "Include merged printable accessories: " + ", ".join(accessories) + "."


def _improve_hunyuan_prompt(prompt: str) -> str:
    required = ["printable", "watertight", "stable base"]
    missing = [item for item in required if item not in prompt.lower()]
    if not missing:
        return " ".join(prompt.split())
    return " ".join(f"{prompt} Include {', '.join(missing)}.".split())


def _summarize_intent(intent: CharacterIntent) -> str:
    return (
        f"role={intent.role}; styles={','.join(intent.styles)}; "
        f"use_case={intent.use_case}; pose={intent.pose}"
    )


def _raw_prompt_assumption(raw_prompt: str) -> str:
    word_count = len(raw_prompt.split())
    return f"Raw user prompt was interpreted into structured fields ({word_count} words)."
