"""Prompt routing and pipeline dispatch for STL generation jobs."""

from __future__ import annotations

import re

from src.agents.cad.pipeline import compose_plan as compose_cad_plan
from src.agents.character.pipeline import compose_plan as compose_character_plan
from src.shared.knowledge import load_default_knowledge
from src.shared.models import PipelinePlan, PipelineRequest, RouteDecision

CHARACTER_PATTERNS: list[tuple[str, str]] = [
    (r"\b(chibi|anime|cartoon|cute|polymer clay)\b", "matched character style keyword"),
    (
        r"\b(character|person|doctor|engineer|teacher|graduation|graduate)\b",
        "matched character role keyword",
    ),
    (r"\b(miniature|figurine|mug topper|figure)\b", "matched figurine keyword"),
]

CAD_PATTERNS: list[tuple[str, str]] = [
    (
        r"\b(phone stand|box|case|organizer|organiser|keychain|display stand)\b",
        "matched CAD object keyword",
    ),
    (
        r"\b(cookie cutter|name plate|medal|coin|frame|holder|mug base|parametric text)\b",
        "matched CAD product keyword",
    ),
    (r"\b(mechanical|bracket|mount|fixture|parametric)\b", "matched mechanical keyword"),
]


def classify_request(request: PipelineRequest) -> RouteDecision:
    text = f"{request.prompt} {request.additional_instructions}".lower()

    if request.requested_engine == "cadquery":
        return RouteDecision(
            pipeline="parametric_cad",
            confidence=1.0,
            reason="manual engine override: cadquery",
            selected_engine="cadquery",
            selected_skill=request.selected_skill or "cadquery/generate_stl.md",
        )

    if request.requested_engine == "blender":
        return RouteDecision(
            pipeline="organic_character",
            confidence=1.0,
            reason="manual engine override: blender",
            selected_engine="blender",
            selected_skill=request.selected_skill or "blender/generate_stl.md",
        )

    character_hits = _matches(text, CHARACTER_PATTERNS)
    cad_hits = _matches(text, CAD_PATTERNS)

    if character_hits and len(character_hits) > len(cad_hits):
        return RouteDecision(
            pipeline="organic_character",
            confidence=_confidence(character_hits, cad_hits),
            reason=_reason(character_hits),
            selected_engine="blender",
            selected_skill=request.selected_skill or "blender/generate_character.md",
        )

    if cad_hits:
        return RouteDecision(
            pipeline="parametric_cad",
            confidence=_confidence(cad_hits, character_hits),
            reason=_reason(cad_hits),
            selected_engine="cadquery",
            selected_skill=request.selected_skill or "cadquery/generate_stl.md",
        )

    return RouteDecision(
        pipeline="parametric_cad",
        confidence=0.55,
        reason="no strong character signal; defaulted to conservative parametric CAD route",
        selected_engine="cadquery",
        selected_skill=request.selected_skill or "cadquery/generate_stl.md",
    )


def compose_pipeline_plan(request: PipelineRequest) -> PipelinePlan:
    decision = classify_request(request)
    knowledge = load_default_knowledge()

    if decision.pipeline == "organic_character":
        return compose_character_plan(request, decision, knowledge)
    return compose_cad_plan(request, decision, knowledge)


def _matches(text: str, patterns: list[tuple[str, str]]) -> list[str]:
    reasons: list[str] = []
    for pattern, reason in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            matched = match.group(0)
            reasons.append(f"{reason}: {matched}")
    return reasons


def _confidence(primary_hits: list[str], competing_hits: list[str]) -> float:
    score = 0.65 + min(len(primary_hits), 3) * 0.1 - min(len(competing_hits), 2) * 0.05
    return max(0.5, min(score, 0.95))


def _reason(hits: list[str]) -> str:
    return "; ".join(hits)
