"""Knowledge and Blender skill selection for character jobs."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

from src.agents.character.intent import CharacterIntent
from src.shared.knowledge import KnowledgeEngine, KnowledgePack

DEFAULT_PRIMARY_SKILL = "blender/generate_character.md"
SUPPORTING_BLENDER_SKILLS = [
    "blender/character_builder.md",
    "blender/hair_builder.md",
    "blender/face_builder.md",
    "blender/pose_builder.md",
    "blender/boolean_cleanup.md",
    "blender/mesh_repair.md",
    "blender/retopology.md",
    "blender/auto_decimate.md",
    "blender/printability_checker.md",
    "blender/stl_exporter.md",
]


class CharacterLibrarySelection(BaseModel):
    packs: list[KnowledgePack] = Field(default_factory=list)
    primary_skill: str = DEFAULT_PRIMARY_SKILL
    supporting_skills: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


def select_character_libraries(
    intent: CharacterIntent,
    knowledge: KnowledgeEngine,
    requested_skill: str | None = None,
    project_root: Path | None = None,
) -> CharacterLibrarySelection:
    tags = {
        intent.role,
        *intent.role_modifiers,
        *intent.styles,
        intent.use_case,
        "character",
        "printability",
        "hair",
        "face",
        "pose",
        "clothes",
    }
    packs = _dedupe(knowledge.match_tags(tags))
    primary_skill, warnings = _select_primary_skill(requested_skill, project_root)
    supporting = _existing_supporting_skills(project_root, warnings)

    return CharacterLibrarySelection(
        packs=packs,
        primary_skill=primary_skill,
        supporting_skills=supporting,
        warnings=knowledge.warnings + warnings,
    )


def _select_primary_skill(
    requested_skill: str | None,
    project_root: Path | None,
) -> tuple[str, list[str]]:
    if requested_skill is None:
        return DEFAULT_PRIMARY_SKILL, []
    if project_root is None or (project_root / "skills" / requested_skill).exists():
        return requested_skill, []
    return (
        DEFAULT_PRIMARY_SKILL,
        [f"Missing requested Blender skill: {requested_skill}; using {DEFAULT_PRIMARY_SKILL}."],
    )


def _existing_supporting_skills(
    project_root: Path | None,
    warnings: list[str],
) -> list[str]:
    if project_root is None:
        return list(SUPPORTING_BLENDER_SKILLS)
    existing: list[str] = []
    for skill in SUPPORTING_BLENDER_SKILLS:
        if (project_root / "skills" / skill).exists():
            existing.append(skill)
        else:
            warnings.append(f"Missing supporting Blender skill: {skill}.")
    return existing


def _dedupe(packs: list[KnowledgePack]) -> list[KnowledgePack]:
    seen: set[str] = set()
    deduped: list[KnowledgePack] = []
    for pack in packs:
        if pack.id not in seen:
            seen.add(pack.id)
            deduped.append(pack)
    return deduped
