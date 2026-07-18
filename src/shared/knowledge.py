"""Shared JSON knowledge-pack loading for all generation pipelines."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from backend.app.core.config import BASE_DIR


class KnowledgePack(BaseModel):
    id: str
    name: str
    category: str
    tags: list[str] = Field(default_factory=list)
    description: str
    rules: list[str] = Field(default_factory=list)
    examples: list[str] = Field(default_factory=list)


class KnowledgeEngine:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.warnings: list[str] = []
        self._packs = self._load_packs()

    def all_packs(self) -> list[KnowledgePack]:
        return list(self._packs)

    def by_category(self, category: str) -> list[KnowledgePack]:
        return [pack for pack in self._packs if pack.category == category]

    def match_tags(self, tags: set[str]) -> list[KnowledgePack]:
        normalized = {tag.lower() for tag in tags}
        return [
            pack
            for pack in self._packs
            if normalized.intersection({tag.lower() for tag in pack.tags})
        ]

    def _load_packs(self) -> list[KnowledgePack]:
        if not self.root.exists():
            self.warnings.append(f"Knowledge root does not exist: {self.root}")
            return []

        packs: list[KnowledgePack] = []
        for path in sorted(self.root.glob("*/*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                packs.append(KnowledgePack.model_validate(data))
            except (OSError, json.JSONDecodeError, ValidationError) as exc:
                self.warnings.append(f"Skipping knowledge pack {path}: {exc}")
        return packs


def load_default_knowledge() -> KnowledgeEngine:
    return KnowledgeEngine(BASE_DIR / "knowledge")
