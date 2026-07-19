"""Deterministic CAD intent analysis."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

CadConfidence = Literal["specific", "generic", "fallback"]

SUBTYPE_RULES: list[tuple[str, str, str, CadConfidence]] = [
    (
        "phone_stand",
        "Phone Stand",
        r"\b(phone\s+stand|phone\s+holder\s+stand)\b",
        "specific",
    ),
    ("cookie_cutter", "Cookie Cutter", r"\b(cookie\s+cutter|pastry\s+cutter)\b", "specific"),
    ("display_stand", "Display Stand", r"\b(display\s+stand|figure\s+stand)\b", "specific"),
    ("mug_base", "Mug Base", r"\b(mug\s+base|mug\s+topper\s+base)\b", "specific"),
    ("name_plate", "Name Plate", r"\b(name\s+plate|desk\s+plate)\b", "specific"),
    ("parametric_text", "Parametric Text", r"\b(parametric\s+text|3d\s+text)\b", "specific"),
    ("organizer", "Organizer", r"\b(organizer|organiser|desk\s+organizer)\b", "specific"),
    ("keychain", "Keychain", r"\b(keychain|key\s+tag)\b", "specific"),
    ("medal", "Medal", r"\bmedal\b", "specific"),
    ("coin", "Coin", r"\b(coin|token)\b", "specific"),
    ("frame", "Frame", r"\b(frame|photo\s+frame)\b", "specific"),
    ("box", "Box", r"\b(box|case|container)\b", "specific"),
    ("holder", "Holder", r"\b(holder|stand)\b", "generic"),
    ("mechanical_part", "Mechanical Part", r"\b(bracket|mount|fixture|mechanical)\b", "generic"),
]


class CadIntent(BaseModel):
    object_subtype: str
    object_type: str
    confidence: CadConfidence
    dimensions_mm: dict[str, float | str] = Field(default_factory=dict)
    text_value: str | None = None
    material: str = "PLA"
    printer_process: str = "FDM"
    support_free: bool = True
    matched_terms: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


def analyze_cad_intent(prompt: str, additional: str = "") -> CadIntent:
    text = f"{prompt} {additional}".strip()
    lowered = text.lower()
    subtype, object_type, confidence, matched_terms = _classify(lowered)
    dimensions = _extract_dimensions(lowered)
    text_value = _extract_text_value(text)

    return CadIntent(
        object_subtype=subtype,
        object_type=object_type,
        confidence=confidence,
        dimensions_mm=dimensions,
        text_value=text_value,
        material=_extract_material(lowered),
        printer_process=_extract_printer_process(lowered),
        support_free="requires support" not in lowered and "not support free" not in lowered,
        matched_terms=matched_terms,
        assumptions=_assumptions(subtype, dimensions, confidence),
    )


def _classify(text: str) -> tuple[str, str, CadConfidence, list[str]]:
    for subtype, label, pattern, confidence in SUBTYPE_RULES:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return subtype, label, confidence, [match.group(0)]
    return "mechanical_part", "Mechanical Part", "fallback", []


def _extract_dimensions(text: str) -> dict[str, float | str]:
    dimensions: dict[str, float | str] = {}
    patterns = {
        "height": r"height\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "width": r"width\s+(\d+(?:\.\d+)?)\s*(?:mm)?|(\d+(?:\.\d+)?)\s*mm\s+wide",
        "depth": r"depth\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "length": r"length\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "diameter": r"diameter\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "radius": r"radius\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "wall_thickness": (
            r"(?:wall\s+thickness\s+(\d+(?:\.\d+)?)|"
            r"(\d+(?:\.\d+)?)\s*mm\s+wall\s+thickness|"
            r"(\d+(?:\.\d+)?)\s*mm\s+thickness)"
        ),
        "fillet": r"(\d+(?:\.\d+)?)\s*mm\s+fillet",
        "chamfer": r"(\d+(?:\.\d+)?)\s*mm\s+chamfer",
        "viewing_angle_degrees": r"(?:viewing\s+)?angle\s+(\d+(?:\.\d+)?)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            value = next(group for group in match.groups() if group is not None)
            dimensions[key] = float(value)
    return dimensions


def _extract_text_value(text: str) -> str | None:
    match = re.search(r"\b(?:says|saying)\s+([A-Za-z0-9 _-]{1,40})", text)
    if match:
        return match.group(1).strip()
    match = re.search(
        r"\bfor\s+([A-Za-z0-9_-]{1,40})"
        r"(?=\s+(?:length|height|width|radius|diameter|depth)|$)",
        text,
    )
    if match:
        return match.group(1).strip()
    match = re.search(r"\b(?:text|name)\s*[:=]?\s+([A-Za-z0-9 _-]{1,40})", text)
    if not match:
        return None
    return match.group(1).strip()


def _extract_material(text: str) -> str:
    if "petg" in text:
        return "PETG"
    if "abs" in text:
        return "ABS"
    return "PLA"


def _extract_printer_process(text: str) -> str:
    if "sla" in text:
        return "SLA"
    return "FDM"


def _assumptions(
    subtype: str,
    dimensions: dict[str, float | str],
    confidence: CadConfidence,
) -> list[str]:
    assumptions: list[str] = []
    if confidence == "fallback":
        assumptions.append("No specific CAD subtype matched; using mechanical_part defaults.")
    if subtype == "phone_stand" and "viewing_angle_degrees" not in dimensions:
        assumptions.append("Viewing angle not specified; assume 65 degrees.")
    if not dimensions:
        assumptions.append("No explicit dimensions found; use conservative printable defaults.")
    return assumptions
