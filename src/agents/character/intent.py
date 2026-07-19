"""Deterministic intent analysis for organic character jobs."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

CharacterRole = Literal["doctor", "engineer", "teacher", "graduation", "character"]
CharacterUseCase = Literal[
    "mug_topper",
    "cake_topper",
    "miniature",
    "display_figure",
    "figurine",
]


class CharacterIntent(BaseModel):
    role: CharacterRole = "character"
    role_modifiers: list[str] = Field(default_factory=list)
    styles: list[str] = Field(default_factory=list)
    use_case: CharacterUseCase = "figurine"
    pose: str = "stable standing pose on integrated round base"
    face_profile: str = "large friendly eyes and simplified expressive features"
    hair_profile: str = "chunky merged printable hair masses"
    clothing_profile: str = "simplified printable outfit"
    accessories: list[str] = Field(default_factory=list)
    matched_terms: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


ROLE_PATTERNS: list[tuple[CharacterRole, str]] = [
    ("doctor", r"\b(doctor|physician|nurse|medical)\b"),
    ("engineer", r"\b(engineer|engineering|mechanic|technician)\b"),
    ("teacher", r"\b(teacher|professor|instructor)\b"),
    ("graduation", r"\b(graduation|graduate|graduating|cap\s+and\s+gown)\b"),
]

STYLE_PATTERNS: list[tuple[str, str]] = [
    ("polymer_clay", r"\b(polymer\s+clay|clay)\b"),
    ("chibi", r"\bchibi\b"),
    ("anime", r"\banime\b"),
    ("cute", r"\bcute\b"),
    ("cartoon", r"\b(cartoon|cartoony)\b"),
]

USE_CASE_PATTERNS: list[tuple[CharacterUseCase, str]] = [
    ("mug_topper", r"\b(mug\s+topper|cup\s+topper)\b"),
    ("cake_topper", r"\b(cake\s+topper|cupcake\s+topper)\b"),
    ("miniature", r"\b(miniature|mini)\b"),
    ("display_figure", r"\b(display\s+figure|display\s+stand)\b"),
    ("figurine", r"\b(figurine|figure|character)\b"),
]


def analyze_character_intent(prompt: str, additional: str = "") -> CharacterIntent:
    text = f"{prompt} {additional}".strip()
    lowered = text.lower()
    role, role_modifiers, matched_terms = _classify_role(lowered)
    styles = _detect_styles(lowered)
    use_case = _detect_use_case(lowered)
    accessories = _detect_accessories(lowered, role, role_modifiers)

    return CharacterIntent(
        role=role,
        role_modifiers=role_modifiers,
        styles=styles,
        use_case=use_case,
        clothing_profile=_clothing_profile(role),
        accessories=accessories,
        matched_terms=matched_terms,
        assumptions=_assumptions(styles, use_case),
    )


def _classify_role(text: str) -> tuple[CharacterRole, list[str], list[str]]:
    matched: list[tuple[CharacterRole, str]] = []
    for role, pattern in ROLE_PATTERNS:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            matched.append((role, match.group(0)))

    if not matched:
        return "character", [], []

    primary = next((role for role, _term in matched if role != "graduation"), matched[0][0])
    modifiers = [role for role, _term in matched if role != primary]
    return primary, list(dict.fromkeys(modifiers)), [term for _role, term in matched]


def _detect_styles(text: str) -> list[str]:
    styles = [
        style
        for style, pattern in STYLE_PATTERNS
        if re.search(pattern, text, flags=re.IGNORECASE)
    ]
    return styles or ["cute", "cartoon"]


def _detect_use_case(text: str) -> CharacterUseCase:
    for use_case, pattern in USE_CASE_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            return use_case
    return "figurine"


def _detect_accessories(
    text: str,
    role: CharacterRole,
    role_modifiers: list[str],
) -> list[str]:
    role_accessories: dict[str, list[str]] = {
        "doctor": ["doctor", "stethoscope"],
        "engineer": ["engineer", "hard hat", "wrench"],
        "teacher": ["teacher", "book"],
        "graduation": ["graduation cap", "diploma"],
        "character": [],
    }
    accessories = list(role_accessories[role])
    for modifier in role_modifiers:
        accessories.extend(role_accessories.get(modifier, []))
    if "glasses" in text:
        accessories.append("glasses")
    if "diploma" in text and "diploma" not in accessories:
        accessories.append("diploma")
    return list(dict.fromkeys(accessories))


def _clothing_profile(role: CharacterRole) -> str:
    profiles = {
        "doctor": "simplified lab coat with merged medical details",
        "engineer": "simplified engineer outfit with merged tools",
        "teacher": "simplified teacher outfit with merged classroom accessory",
        "graduation": "simplified graduation gown and cap",
        "character": "simplified printable outfit",
    }
    return profiles[role]


def _assumptions(styles: list[str], use_case: CharacterUseCase) -> list[str]:
    assumptions = ["No exact dimensions provided; use figurine-safe defaults."]
    if not styles:
        assumptions.append("No style detected; use cute cartoon defaults.")
    if use_case in {"mug_topper", "cake_topper"}:
        assumptions.append("Topper use case detected; include a stable integrated base.")
    return assumptions
