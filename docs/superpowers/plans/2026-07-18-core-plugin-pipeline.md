# Core Plugin Pipeline MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an enforceable plugin-based prompt intelligence layer that routes each STL job to Organic Character or Parametric CAD and writes safe intermediate artifacts before execution.

**Architecture:** Keep the existing FastAPI/React job-folder architecture. Add a focused `src/` package for shared pipeline models, JSON knowledge loading, deterministic routing, and two pipeline plugins. Integrate this layer into `WorkspaceManager.create_job()` so every new job records a `pipeline_plan` and writes either character enhanced-prompt artifacts or CAD engineering-spec artifacts.

**Tech Stack:** Python 3.12+, Pydantic, FastAPI backend, JSON knowledge packs, pytest, ruff, mypy, existing React frontend unchanged for this milestone.

## Global Constraints

- Do not install or run Hunyuan3D in this milestone.
- Do not install or run PromptEnhancer in this milestone.
- Do not add GPU orchestration or model download management.
- Do not replace the existing FastAPI/React job-folder flow.
- Do not add a database.
- Do not build a monolithic generation service.
- Never send raw user prompts as execution prompts.
- Character jobs must generate `artifacts/enhanced_prompt.json` and `artifacts/enhanced_prompt.md`.
- CAD jobs must generate `artifacts/engineering_spec.json`, `artifacts/engineering_spec.md`, and `artifacts/cadquery_prompt.md`.
- Quality loop defaults are `max_iterations = 3` and `score_threshold = 80`.
- Knowledge packs are JSON files under the requested `knowledge/` taxonomy.

---

## File Structure

- Create `src/__init__.py`: package marker for the new intelligence layer.
- Create `src/shared/__init__.py`: exports shared models and helper functions.
- Create `src/shared/models.py`: Pydantic request, route, quality-loop, validation-policy, intermediate-artifact, enhanced-prompt, engineering-spec, and pipeline-plan models.
- Create `src/shared/defaults.py`: conservative printability and quality-loop defaults shared by both pipelines.
- Create `src/shared/knowledge.py`: JSON knowledge-pack loader with category and tag lookup.
- Create `src/shared/router.py`: deterministic prompt classifier and plugin dispatcher.
- Create `src/agents/__init__.py`: agent package marker.
- Create `src/agents/character/__init__.py`: character plugin exports.
- Create `src/agents/character/manifest.json`: character plugin manifest.
- Create `src/agents/character/pipeline.py`: organic character enhanced-prompt composer.
- Create `src/agents/cad/__init__.py`: CAD plugin exports.
- Create `src/agents/cad/manifest.json`: CAD plugin manifest.
- Create `src/agents/cad/pipeline.py`: engineering-spec and CadQuery prompt composer.
- Create starter JSON files under `knowledge/characters`, `knowledge/faces`, `knowledge/hair`, `knowledge/clothes`, `knowledge/poses`, `knowledge/styles`, `knowledge/materials`, `knowledge/cad_rules`, `knowledge/printing_rules`, `knowledge/prompt_templates`, `knowledge/repair_rules`, `knowledge/validators`, `knowledge/engineering`, and `knowledge/manufacturing`.
- Modify `backend/app/schemas/jobs.py`: add `pipeline_plan: dict[str, object] | None` to `JobResponse`.
- Modify `backend/app/services/workspace.py`: compose pipeline plans, write intermediate artifacts, add `pipeline_plan` to `job.json`, and extend `workspace.md`.
- Create `tests/backend/test_pipeline_models.py`: model/default behavior.
- Create `tests/backend/test_knowledge_engine.py`: knowledge loading behavior.
- Create `tests/backend/test_pipeline_router.py`: routing behavior.
- Create `tests/backend/test_character_pipeline.py`: enhanced-prompt behavior.
- Create `tests/backend/test_cad_pipeline.py`: engineering-spec behavior.
- Modify `tests/backend/test_workspace.py`: job artifact and raw-prompt safeguard tests.

---

### Task 1: Shared Pipeline Models And Defaults

**Files:**
- Create: `src/__init__.py`
- Create: `src/shared/__init__.py`
- Create: `src/shared/models.py`
- Create: `src/shared/defaults.py`
- Test: `tests/backend/test_pipeline_models.py`

**Interfaces:**
- Produces: `PipelineRequest`, `RouteDecision`, `IntermediateArtifact`, `QualityLoop`, `ValidationPolicy`, `EnhancedPrompt`, `EngineeringSpec`, `PipelinePlan`.
- Produces: `default_quality_loop() -> QualityLoop`.
- Produces: `default_validation_policy() -> ValidationPolicy`.
- Consumes: no project-specific code.

- [ ] **Step 1: Write the failing model/default tests**

Create `tests/backend/test_pipeline_models.py`:

```python
from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.models import IntermediateArtifact, PipelinePlan, PipelineRequest


def test_default_quality_loop_matches_project_policy() -> None:
    quality_loop = default_quality_loop()

    assert quality_loop.max_iterations == 3
    assert quality_loop.score_threshold == 80
    assert quality_loop.evaluation_categories == [
        "geometry",
        "topology",
        "printability",
        "visual_quality",
        "output_completeness",
    ]


def test_default_validation_policy_enforces_print_rules() -> None:
    policy = default_validation_policy()

    assert policy.watertight_mesh is True
    assert policy.no_non_manifold is True
    assert policy.minimum_wall_thickness_mm == 0.8
    assert policy.minimum_feature_size_mm == 0.6
    assert policy.support_free_if_possible is True
    assert policy.round_sharp_edges is True
    assert policy.merge_loose_parts is True


def test_pipeline_plan_serializes_artifact_metadata() -> None:
    request = PipelineRequest(
        prompt="make a phone stand",
        additional_instructions="PLA, support free",
        requested_engine="auto",
        quality="balanced",
        selected_skill=None,
    )
    artifact = IntermediateArtifact(
        path="artifacts/engineering_spec.json",
        kind="engineering_spec",
        format="json",
        role="execution_source",
        content="{\"object_type\": \"Phone Stand\"}",
    )
    plan = PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=0.95,
        route_reason="matched CAD object keyword: phone stand",
        requested_engine=request.requested_engine,
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
        intermediate_artifacts=[artifact],
        knowledge_references=["cad_rules/phone_stand"],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=[],
    )

    payload = plan.to_job_metadata()

    assert payload["pipeline"] == "parametric_cad"
    assert payload["intermediate_artifacts"][0]["path"] == "artifacts/engineering_spec.json"
    assert "content" not in payload["intermediate_artifacts"][0]
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_pipeline_models.py -v
```

Expected: fail with `ModuleNotFoundError: No module named 'src'`.

- [ ] **Step 3: Add package markers**

Create `src/__init__.py`:

```python
"""STL Creator pipeline intelligence package."""
```

Create `src/shared/__init__.py`:

```python
"""Shared pipeline intelligence models and utilities."""

from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.models import (
    EngineeringSpec,
    EnhancedPrompt,
    IntermediateArtifact,
    PipelinePlan,
    PipelineRequest,
    QualityLoop,
    RouteDecision,
    ValidationPolicy,
)

__all__ = [
    "EngineeringSpec",
    "EnhancedPrompt",
    "IntermediateArtifact",
    "PipelinePlan",
    "PipelineRequest",
    "QualityLoop",
    "RouteDecision",
    "ValidationPolicy",
    "default_quality_loop",
    "default_validation_policy",
]
```

- [ ] **Step 4: Implement shared models**

Create `src/shared/models.py`:

```python
"""Pydantic models for pipeline routing and intermediate generation plans."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

PipelineType = Literal["organic_character", "parametric_cad"]
EngineType = Literal["auto", "cadquery", "blender"]
QualityLevel = Literal["fast", "balanced", "accuracy"]


class PipelineRequest(BaseModel):
    prompt: str = Field(min_length=1)
    additional_instructions: str = ""
    requested_engine: EngineType = "auto"
    quality: QualityLevel = "balanced"
    selected_skill: str | None = None


class RouteDecision(BaseModel):
    pipeline: PipelineType
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str
    selected_engine: Literal["cadquery", "blender"]
    selected_skill: str


class QualityLoop(BaseModel):
    max_iterations: int = Field(default=3, ge=1, le=3)
    score_threshold: int = Field(default=80, ge=1, le=100)
    evaluation_categories: list[str]


class ValidationPolicy(BaseModel):
    watertight_mesh: bool = True
    no_non_manifold: bool = True
    minimum_wall_thickness_mm: float = 0.8
    minimum_feature_size_mm: float = 0.6
    support_free_if_possible: bool = True
    round_sharp_edges: bool = True
    automatic_fillets: bool = True
    automatic_chamfers: bool = True
    repair_intersecting_meshes: bool = True
    repair_holes: bool = True
    merge_loose_parts: bool = True


class IntermediateArtifact(BaseModel):
    path: str
    kind: str
    format: Literal["json", "markdown"]
    role: Literal["execution_source", "supporting_context"]
    content: str

    def to_metadata(self) -> dict[str, str]:
        return {
            "path": self.path,
            "kind": self.kind,
            "format": self.format,
            "role": self.role,
        }


class EnhancedPrompt(BaseModel):
    intent_summary: str
    rewritten_prompt: str
    applied_styles: list[str] = Field(default_factory=list)
    applied_libraries: list[str] = Field(default_factory=list)
    printability_constraints: list[str] = Field(default_factory=list)
    negative_constraints: list[str] = Field(default_factory=list)


class EngineeringSpec(BaseModel):
    object_type: str
    material: str = "PLA"
    printer_process: str = "FDM"
    dimensions_mm: dict[str, float | str] = Field(default_factory=dict)
    functional_requirements: list[str] = Field(default_factory=list)
    wall_thickness_mm: float = 2.4
    minimum_feature_size_mm: float = 0.6
    fillet_mm: float = 2.0
    chamfer_mm: float = 0.5
    support_free: bool = True
    export_formats: list[str] = Field(default_factory=lambda: ["STEP", "STL"])
    validation_threshold: int = 80


class PipelinePlan(BaseModel):
    pipeline: PipelineType
    route_confidence: float = Field(ge=0.0, le=1.0)
    route_reason: str
    requested_engine: EngineType
    selected_engine: Literal["cadquery", "blender"]
    selected_skill: str
    intermediate_artifacts: list[IntermediateArtifact]
    knowledge_references: list[str]
    quality_loop: QualityLoop
    validation_policy: ValidationPolicy
    warnings: list[str] = Field(default_factory=list)

    def to_job_metadata(self) -> dict[str, object]:
        data = self.model_dump(exclude={"intermediate_artifacts"})
        data["intermediate_artifacts"] = [
            artifact.to_metadata() for artifact in self.intermediate_artifacts
        ]
        return data
```

- [ ] **Step 5: Implement shared defaults**

Create `src/shared/defaults.py`:

```python
"""Conservative shared defaults for pipeline plans."""

from __future__ import annotations

from src.shared.models import QualityLoop, ValidationPolicy


def default_quality_loop() -> QualityLoop:
    return QualityLoop(
        max_iterations=3,
        score_threshold=80,
        evaluation_categories=[
            "geometry",
            "topology",
            "printability",
            "visual_quality",
            "output_completeness",
        ],
    )


def default_validation_policy() -> ValidationPolicy:
    return ValidationPolicy(
        watertight_mesh=True,
        no_non_manifold=True,
        minimum_wall_thickness_mm=0.8,
        minimum_feature_size_mm=0.6,
        support_free_if_possible=True,
        round_sharp_edges=True,
        automatic_fillets=True,
        automatic_chamfers=True,
        repair_intersecting_meshes=True,
        repair_holes=True,
        merge_loose_parts=True,
    )
```

- [ ] **Step 6: Verify task tests pass**

Run:

```powershell
python -m pytest tests/backend/test_pipeline_models.py -v
```

Expected: all tests pass.

- [ ] **Step 7: Commit**

Run:

```powershell
git add src tests/backend/test_pipeline_models.py
git commit -m "feat: add pipeline plan models"
```

---

### Task 2: JSON Knowledge Engine

**Files:**
- Create: `src/shared/knowledge.py`
- Create: `knowledge/*/*.json`
- Test: `tests/backend/test_knowledge_engine.py`

**Interfaces:**
- Consumes: `KnowledgePack` model defined in `src.shared.knowledge`.
- Produces: `KnowledgeEngine(root: Path)`.
- Produces: `KnowledgeEngine.all_packs() -> list[KnowledgePack]`.
- Produces: `KnowledgeEngine.by_category(category: str) -> list[KnowledgePack]`.
- Produces: `KnowledgeEngine.match_tags(tags: set[str]) -> list[KnowledgePack]`.
- Produces: `load_default_knowledge() -> KnowledgeEngine`.

- [ ] **Step 1: Write failing knowledge tests**

Create `tests/backend/test_knowledge_engine.py`:

```python
from pathlib import Path

from src.shared.knowledge import KnowledgeEngine, load_default_knowledge


def test_knowledge_engine_loads_json_packs(tmp_path: Path) -> None:
    pack_dir = tmp_path / "styles"
    pack_dir.mkdir()
    (pack_dir / "cute.json").write_text(
        """
        {
          "id": "cute_style",
          "name": "Cute Style",
          "category": "styles",
          "tags": ["cute", "character"],
          "description": "Rounded friendly forms.",
          "rules": ["Use soft proportions."]
        }
        """,
        encoding="utf-8",
    )

    engine = KnowledgeEngine(tmp_path)

    packs = engine.by_category("styles")
    assert len(packs) == 1
    assert packs[0].id == "cute_style"
    assert packs[0].rules == ["Use soft proportions."]


def test_knowledge_engine_matches_tags() -> None:
    engine = load_default_knowledge()

    matches = engine.match_tags({"chibi", "doctor"})
    ids = {pack.id for pack in matches}

    assert "style_chibi" in ids
    assert "character_doctor" in ids


def test_knowledge_engine_ignores_invalid_json(tmp_path: Path) -> None:
    pack_dir = tmp_path / "styles"
    pack_dir.mkdir()
    (pack_dir / "broken.json").write_text("{", encoding="utf-8")

    engine = KnowledgeEngine(tmp_path)

    assert engine.all_packs() == []
    assert engine.warnings
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_knowledge_engine.py -v
```

Expected: fail because `src.shared.knowledge` does not exist.

- [ ] **Step 3: Implement the knowledge loader**

Create `src/shared/knowledge.py`:

```python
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
```

- [ ] **Step 4: Add starter knowledge taxonomy and packs**

Create these directories and JSON files:

```text
knowledge/characters/doctor.json
knowledge/characters/engineer.json
knowledge/characters/graduation.json
knowledge/characters/teacher.json
knowledge/faces/cute_face.json
knowledge/hair/printable_hair.json
knowledge/clothes/professional_outfits.json
knowledge/poses/stable_poses.json
knowledge/styles/anime.json
knowledge/styles/cartoon.json
knowledge/styles/chibi.json
knowledge/styles/cute.json
knowledge/styles/polymer_clay.json
knowledge/materials/pla.json
knowledge/cad_rules/phone_stand.json
knowledge/cad_rules/boxes.json
knowledge/cad_rules/keychains.json
knowledge/cad_rules/cookie_cutters.json
knowledge/printing_rules/fdm_printability.json
knowledge/prompt_templates/character_prompt.json
knowledge/prompt_templates/cadquery_prompt.json
knowledge/repair_rules/mesh_repair.json
knowledge/validators/stl_validator.json
knowledge/engineering/engineering_spec_defaults.json
knowledge/manufacturing/support_free_fdm.json
```

Use this shape for each file, changing `id`, `name`, `category`, `tags`, `description`, and `rules` to match the file:

```json
{
  "id": "style_chibi",
  "name": "Chibi Style",
  "category": "styles",
  "tags": ["chibi", "cute", "character"],
  "description": "Large-head stylized character proportions for printable figurines.",
  "rules": [
    "Use a large head and compact body proportions.",
    "Keep fingers, hair spikes, and accessories thick enough for FDM printing.",
    "Prefer a single stable base or wide stance."
  ],
  "examples": [
    "Chibi graduation figure holding a diploma on a round base."
  ]
}
```

- [ ] **Step 5: Verify task tests pass**

Run:

```powershell
python -m pytest tests/backend/test_knowledge_engine.py -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

Run:

```powershell
git add src/shared/knowledge.py knowledge tests/backend/test_knowledge_engine.py
git commit -m "feat: add shared knowledge engine"
```

---

### Task 3: Deterministic Pipeline Router

**Files:**
- Create: `src/shared/router.py`
- Test: `tests/backend/test_pipeline_router.py`

**Interfaces:**
- Consumes: `PipelineRequest`, `RouteDecision`.
- Produces: `classify_request(request: PipelineRequest) -> RouteDecision`.
- Produces: `compose_pipeline_plan(request: PipelineRequest) -> PipelinePlan`.

- [ ] **Step 1: Write failing router tests**

Create `tests/backend/test_pipeline_router.py`:

```python
from src.shared.models import PipelineRequest
from src.shared.router import classify_request, compose_pipeline_plan


def test_routes_character_prompt_to_organic_character() -> None:
    request = PipelineRequest(
        prompt="Create a cute chibi doctor graduation character mug topper",
        requested_engine="auto",
        quality="balanced",
    )

    decision = classify_request(request)

    assert decision.pipeline == "organic_character"
    assert decision.selected_engine == "blender"
    assert decision.selected_skill == "blender/generate_character.md"
    assert decision.confidence >= 0.8


def test_routes_cad_prompt_to_parametric_cad() -> None:
    request = PipelineRequest(
        prompt="Make a support-free phone stand for PLA with 65 degree viewing angle",
        requested_engine="auto",
        quality="balanced",
    )

    decision = classify_request(request)

    assert decision.pipeline == "parametric_cad"
    assert decision.selected_engine == "cadquery"
    assert decision.selected_skill == "cadquery/generate_stl.md"
    assert "phone stand" in decision.reason


def test_manual_cadquery_engine_keeps_auditable_route() -> None:
    request = PipelineRequest(
        prompt="A chibi engineer holding a wrench",
        requested_engine="cadquery",
        quality="balanced",
    )

    plan = compose_pipeline_plan(request)

    assert plan.requested_engine == "cadquery"
    assert plan.pipeline == "organic_character"
    assert plan.selected_engine == "blender"
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_pipeline_router.py -v
```

Expected: fail because `src.shared.router` does not exist.

- [ ] **Step 3: Implement deterministic routing and dispatch**

Create `src/shared/router.py`:

```python
"""Prompt routing and pipeline dispatch for STL generation jobs."""

from __future__ import annotations

import re

from src.agents.cad.pipeline import compose_plan as compose_cad_plan
from src.agents.character.pipeline import compose_plan as compose_character_plan
from src.shared.knowledge import load_default_knowledge
from src.shared.models import PipelineRequest, PipelinePlan, RouteDecision

CHARACTER_PATTERNS: list[tuple[str, str]] = [
    (r"\b(chibi|anime|cartoon|cute|polymer clay)\b", "matched character style keyword"),
    (r"\b(character|person|doctor|engineer|teacher|graduation|graduate)\b", "matched character role keyword"),
    (r"\b(miniature|figurine|mug topper|figure)\b", "matched figurine keyword"),
]

CAD_PATTERNS: list[tuple[str, str]] = [
    (r"\b(phone stand|box|case|organizer|organiser|keychain)\b", "matched CAD object keyword"),
    (r"\b(cookie cutter|name plate|medal|frame|holder)\b", "matched CAD product keyword"),
    (r"\b(mechanical|bracket|mount|fixture|parametric)\b", "matched mechanical keyword"),
]


def classify_request(request: PipelineRequest) -> RouteDecision:
    text = f"{request.prompt} {request.additional_instructions}".lower()

    character_hits = _matches(text, CHARACTER_PATTERNS)
    cad_hits = _matches(text, CAD_PATTERNS)

    if character_hits and len(character_hits) >= len(cad_hits):
        return RouteDecision(
            pipeline="organic_character",
            confidence=_confidence(character_hits, cad_hits),
            reason=_reason(character_hits),
            selected_engine="blender",
            selected_skill=request.selected_skill or "blender/generate_character.md",
        )

    if cad_hits:
        skill = "cadquery/generate_stl.md"
        return RouteDecision(
            pipeline="parametric_cad",
            confidence=_confidence(cad_hits, character_hits),
            reason=_reason(cad_hits),
            selected_engine="cadquery",
            selected_skill=request.selected_skill or skill,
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
```

- [ ] **Step 4: Add temporary plugin stubs so router imports resolve**

Create `src/agents/__init__.py`:

```python
"""Pipeline agent plugins."""
```

Create `src/agents/character/__init__.py`:

```python
"""Organic character pipeline plugin."""
```

Create `src/agents/character/pipeline.py`:

```python
from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine
from src.shared.models import IntermediateArtifact, PipelinePlan, PipelineRequest, RouteDecision


def compose_plan(
    request: PipelineRequest,
    decision: RouteDecision,
    knowledge: KnowledgeEngine,
) -> PipelinePlan:
    return PipelinePlan(
        pipeline="organic_character",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        selected_skill=decision.selected_skill,
        intermediate_artifacts=[
            IntermediateArtifact(
                path="artifacts/enhanced_prompt.md",
                kind="enhanced_prompt",
                format="markdown",
                role="execution_source",
                content=request.prompt,
            )
        ],
        knowledge_references=[pack.id for pack in knowledge.match_tags({"character"})],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings,
    )
```

Create `src/agents/cad/__init__.py`:

```python
"""Parametric CAD pipeline plugin."""
```

Create `src/agents/cad/pipeline.py`:

```python
from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine
from src.shared.models import IntermediateArtifact, PipelinePlan, PipelineRequest, RouteDecision


def compose_plan(
    request: PipelineRequest,
    decision: RouteDecision,
    knowledge: KnowledgeEngine,
) -> PipelinePlan:
    return PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        selected_skill=decision.selected_skill,
        intermediate_artifacts=[
            IntermediateArtifact(
                path="artifacts/engineering_spec.md",
                kind="engineering_spec",
                format="markdown",
                role="execution_source",
                content=request.prompt,
            )
        ],
        knowledge_references=[pack.id for pack in knowledge.match_tags({"cad"})],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings,
    )
```

- [ ] **Step 5: Verify router tests pass**

Run:

```powershell
python -m pytest tests/backend/test_pipeline_router.py -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

Run:

```powershell
git add src/agents src/shared/router.py tests/backend/test_pipeline_router.py
git commit -m "feat: add pipeline router"
```

---

### Task 4: Organic Character Pipeline Plugin

**Files:**
- Create: `src/agents/character/manifest.json`
- Modify: `src/agents/character/pipeline.py`
- Test: `tests/backend/test_character_pipeline.py`

**Interfaces:**
- Consumes: `PipelineRequest`, `RouteDecision`, `KnowledgeEngine`.
- Produces: two artifacts: `artifacts/enhanced_prompt.json` and `artifacts/enhanced_prompt.md`.

- [ ] **Step 1: Write failing character pipeline tests**

Create `tests/backend/test_character_pipeline.py`:

```python
import json

from src.agents.character.pipeline import compose_plan
from src.shared.knowledge import load_default_knowledge
from src.shared.models import PipelineRequest, RouteDecision


def test_character_pipeline_writes_enhanced_prompt_artifacts() -> None:
    request = PipelineRequest(
        prompt="Doctor graduation chibi character mug topper",
        additional_instructions="polymer clay style, stable base",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.95,
        reason="matched character role keyword: doctor",
        selected_engine="blender",
        selected_skill="blender/generate_character.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    artifact_paths = {artifact.path for artifact in plan.intermediate_artifacts}
    assert "artifacts/enhanced_prompt.json" in artifact_paths
    assert "artifacts/enhanced_prompt.md" in artifact_paths
    assert plan.pipeline == "organic_character"
    assert plan.selected_engine == "blender"


def test_character_enhanced_prompt_contains_printability_rules() -> None:
    request = PipelineRequest(
        prompt="Cute anime engineer character",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.9,
        reason="matched character role keyword: engineer",
        selected_engine="blender",
        selected_skill="blender/generate_character.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    json_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/enhanced_prompt.json"
    )
    payload = json.loads(json_artifact.content)

    assert "watertight" in " ".join(payload["printability_constraints"]).lower()
    assert "never send raw prompts" not in payload["rewritten_prompt"].lower()
    assert "Cute anime engineer character" not in payload["rewritten_prompt"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_pipeline.py -v
```

Expected: fail because the stub only writes one markdown artifact.

- [ ] **Step 3: Add character manifest**

Create `src/agents/character/manifest.json`:

```json
{
  "id": "organic_character",
  "label": "Organic Character Pipeline",
  "route_type": "organic_character",
  "supported_object_types": [
    "graduation characters",
    "doctors",
    "engineers",
    "teachers",
    "cartoon",
    "anime",
    "chibi",
    "polymer clay",
    "miniatures",
    "mug toppers"
  ],
  "default_skill": "blender/generate_character.md",
  "expected_outputs": ["model.stl", "model.obj"]
}
```

- [ ] **Step 4: Replace character pipeline implementation**

Replace `src/agents/character/pipeline.py` with:

```python
"""Organic character pipeline plugin."""

from __future__ import annotations

import json

from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine, KnowledgePack
from src.shared.models import (
    EnhancedPrompt,
    IntermediateArtifact,
    PipelinePlan,
    PipelineRequest,
    RouteDecision,
)


def compose_plan(
    request: PipelineRequest,
    decision: RouteDecision,
    knowledge: KnowledgeEngine,
) -> PipelinePlan:
    tags = _extract_tags(request)
    packs = knowledge.match_tags(tags.union({"character", "printability"}))
    enhanced = _build_enhanced_prompt(request, packs)

    return PipelinePlan(
        pipeline="organic_character",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        selected_skill=decision.selected_skill,
        intermediate_artifacts=[
            IntermediateArtifact(
                path="artifacts/enhanced_prompt.json",
                kind="enhanced_prompt",
                format="json",
                role="execution_source",
                content=enhanced.model_dump_json(indent=2),
            ),
            IntermediateArtifact(
                path="artifacts/enhanced_prompt.md",
                kind="enhanced_prompt",
                format="markdown",
                role="execution_source",
                content=_render_markdown(enhanced),
            ),
        ],
        knowledge_references=[pack.id for pack in packs],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings,
    )


def _extract_tags(request: PipelineRequest) -> set[str]:
    text = f"{request.prompt} {request.additional_instructions}".lower()
    known_tags = {
        "anime",
        "cartoon",
        "chibi",
        "cute",
        "doctor",
        "engineer",
        "graduation",
        "polymer",
        "teacher",
    }
    tags = {tag for tag in known_tags if tag in text}
    if "polymer clay" in text:
        tags.add("polymer_clay")
    return tags


def _build_enhanced_prompt(
    request: PipelineRequest,
    packs: list[KnowledgePack],
) -> EnhancedPrompt:
    rules = [rule for pack in packs for rule in pack.rules]
    applied_styles = [pack.name for pack in packs if pack.category == "styles"]
    applied_libraries = [pack.id for pack in packs]
    role = _detect_role(request.prompt)
    style_phrase = ", ".join(applied_styles) if applied_styles else "printable stylized"

    rewritten_prompt = (
        f"Create a {style_phrase} {role} character designed as a 3D-printable STL. "
        "Use simplified readable forms, a stable stance or base, expressive friendly face, "
        "merged accessories, softened details, and thickened fragile features suitable for FDM printing. "
        f"User intent summary: {_summarize(request.prompt)}"
    )
    if request.additional_instructions:
        rewritten_prompt += f" Additional constraints: {_summarize(request.additional_instructions)}"

    return EnhancedPrompt(
        intent_summary=_summarize(request.prompt),
        rewritten_prompt=rewritten_prompt,
        applied_styles=applied_styles,
        applied_libraries=applied_libraries,
        printability_constraints=[
            "Generate a watertight mesh.",
            "Avoid non-manifold geometry.",
            "Use minimum wall thickness of at least 0.8 mm.",
            "Thicken hair, fingers, glasses, tools, diplomas, and accessories.",
            "Merge loose parts into a single printable model unless a multi-part model is requested.",
        ] + rules,
        negative_constraints=[
            "No floating disconnected parts.",
            "No thin unsupported spikes.",
            "No open holes in the mesh.",
            "No raw prompt forwarding to Hunyuan3D.",
        ],
    )


def _render_markdown(enhanced: EnhancedPrompt) -> str:
    payload = json.loads(enhanced.model_dump_json())
    lines = [
        "# Enhanced Character Prompt",
        "",
        "Use this artifact as the execution prompt. Do not generate from `prompt.md` directly.",
        "",
        "## Rewritten Prompt",
        "",
        enhanced.rewritten_prompt,
        "",
        "## Printability Constraints",
    ]
    lines.extend(f"- {item}" for item in payload["printability_constraints"])
    lines.extend(["", "## Negative Constraints"])
    lines.extend(f"- {item}" for item in payload["negative_constraints"])
    return "\n".join(lines) + "\n"


def _detect_role(prompt: str) -> str:
    lowered = prompt.lower()
    for role in ("doctor", "engineer", "teacher", "graduation"):
        if role in lowered:
            return "graduation" if role == "graduation" else role
    return "character"


def _summarize(text: str) -> str:
    return " ".join(text.strip().split())
```

- [ ] **Step 5: Verify character tests pass**

Run:

```powershell
python -m pytest tests/backend/test_character_pipeline.py -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

Run:

```powershell
git add src/agents/character tests/backend/test_character_pipeline.py
git commit -m "feat: add character prompt pipeline"
```

---

### Task 5: Parametric CAD Pipeline Plugin

**Files:**
- Create: `src/agents/cad/manifest.json`
- Modify: `src/agents/cad/pipeline.py`
- Test: `tests/backend/test_cad_pipeline.py`

**Interfaces:**
- Consumes: `PipelineRequest`, `RouteDecision`, `KnowledgeEngine`.
- Produces: `artifacts/engineering_spec.json`, `artifacts/engineering_spec.md`, `artifacts/cadquery_prompt.md`.

- [ ] **Step 1: Write failing CAD pipeline tests**

Create `tests/backend/test_cad_pipeline.py`:

```python
import json

from src.agents.cad.pipeline import compose_plan
from src.shared.knowledge import load_default_knowledge
from src.shared.models import PipelineRequest, RouteDecision


def test_cad_pipeline_writes_engineering_spec_artifacts() -> None:
    request = PipelineRequest(
        prompt="Phone stand for PLA, 120 mm height, 65 degree viewing angle",
        additional_instructions="5 mm thickness, 2 mm fillet, support free",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD object keyword: phone stand",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    paths = {artifact.path for artifact in plan.intermediate_artifacts}
    assert paths == {
        "artifacts/engineering_spec.json",
        "artifacts/engineering_spec.md",
        "artifacts/cadquery_prompt.md",
    }


def test_cad_spec_extracts_phone_stand_defaults() -> None:
    request = PipelineRequest(
        prompt="Phone stand height 120 mm viewing angle 65",
        additional_instructions="PLA FDM support free",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD object keyword: phone stand",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    spec_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/engineering_spec.json"
    )
    spec = json.loads(spec_artifact.content)

    assert spec["object_type"] == "Phone Stand"
    assert spec["material"] == "PLA"
    assert spec["printer_process"] == "FDM"
    assert spec["support_free"] is True
    assert spec["export_formats"] == ["STEP", "STL"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_cad_pipeline.py -v
```

Expected: fail because the stub only writes one markdown artifact.

- [ ] **Step 3: Add CAD manifest**

Create `src/agents/cad/manifest.json`:

```json
{
  "id": "parametric_cad",
  "label": "Parametric CAD Pipeline",
  "route_type": "parametric_cad",
  "supported_object_types": [
    "phone stands",
    "boxes",
    "cases",
    "organizers",
    "keychains",
    "cookie cutters",
    "name plates",
    "medals",
    "frames",
    "holders",
    "mechanical parts"
  ],
  "default_skill": "cadquery/generate_stl.md",
  "expected_outputs": ["model.step", "model.stl"]
}
```

- [ ] **Step 4: Replace CAD pipeline implementation**

Replace `src/agents/cad/pipeline.py` with:

```python
"""Parametric CAD pipeline plugin."""

from __future__ import annotations

import re

from src.shared.defaults import default_quality_loop, default_validation_policy
from src.shared.knowledge import KnowledgeEngine, KnowledgePack
from src.shared.models import (
    EngineeringSpec,
    IntermediateArtifact,
    PipelinePlan,
    PipelineRequest,
    RouteDecision,
)


def compose_plan(
    request: PipelineRequest,
    decision: RouteDecision,
    knowledge: KnowledgeEngine,
) -> PipelinePlan:
    tags = _extract_tags(request)
    packs = knowledge.match_tags(tags.union({"cad", "fdm", "engineering"}))
    spec = _build_engineering_spec(request)

    return PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=decision.confidence,
        route_reason=decision.reason,
        requested_engine=request.requested_engine,
        selected_engine=decision.selected_engine,
        selected_skill=decision.selected_skill,
        intermediate_artifacts=[
            IntermediateArtifact(
                path="artifacts/engineering_spec.json",
                kind="engineering_spec",
                format="json",
                role="execution_source",
                content=spec.model_dump_json(indent=2),
            ),
            IntermediateArtifact(
                path="artifacts/engineering_spec.md",
                kind="engineering_spec",
                format="markdown",
                role="execution_source",
                content=_render_spec_markdown(spec),
            ),
            IntermediateArtifact(
                path="artifacts/cadquery_prompt.md",
                kind="cadquery_prompt",
                format="markdown",
                role="execution_source",
                content=_render_cadquery_prompt(spec, packs),
            ),
        ],
        knowledge_references=[pack.id for pack in packs],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=knowledge.warnings,
    )


def _extract_tags(request: PipelineRequest) -> set[str]:
    text = f"{request.prompt} {request.additional_instructions}".lower()
    tags = {"cad"}
    for tag in ("phone stand", "box", "organizer", "keychain", "cookie cutter"):
        if tag in text:
            tags.add(tag.replace(" ", "_"))
    if "pla" in text:
        tags.add("pla")
    if "fdm" in text:
        tags.add("fdm")
    return tags


def _build_engineering_spec(request: PipelineRequest) -> EngineeringSpec:
    text = f"{request.prompt} {request.additional_instructions}".lower()
    object_type = _detect_object_type(text)
    dimensions = _extract_dimensions(text)

    return EngineeringSpec(
        object_type=object_type,
        material="PLA" if "pla" in text else "PLA",
        printer_process="FDM" if "fdm" in text or "support free" in text else "FDM",
        dimensions_mm=dimensions,
        functional_requirements=_functional_requirements(text),
        wall_thickness_mm=_extract_number_before(text, "mm thickness", default=2.4),
        minimum_feature_size_mm=0.6,
        fillet_mm=_extract_number_before(text, "mm fillet", default=2.0),
        chamfer_mm=0.5,
        support_free="support free" in text or "support-free" in text,
        export_formats=["STEP", "STL"],
        validation_threshold=80,
    )


def _detect_object_type(text: str) -> str:
    object_types = {
        "phone stand": "Phone Stand",
        "cookie cutter": "Cookie Cutter",
        "keychain": "Keychain",
        "name plate": "Name Plate",
        "medal": "Medal",
        "frame": "Frame",
        "holder": "Holder",
        "organizer": "Organizer",
        "box": "Box",
        "case": "Case",
    }
    for keyword, label in object_types.items():
        if keyword in text:
            return label
    return "Parametric Part"


def _extract_dimensions(text: str) -> dict[str, float | str]:
    dimensions: dict[str, float | str] = {}
    height = _extract_number_after(text, "height")
    if height is not None:
        dimensions["height"] = height
    angle = _extract_number_after(text, "angle")
    if angle is not None:
        dimensions["viewing_angle_degrees"] = angle
    return dimensions


def _functional_requirements(text: str) -> list[str]:
    requirements = ["Generate from this Engineering Specification, not from the raw prompt."]
    if "support free" in text or "support-free" in text:
        requirements.append("Design support-free for FDM printing.")
    if "phone stand" in text:
        requirements.append("Include a stable rear support and front lip.")
    return requirements


def _extract_number_after(text: str, label: str) -> float | None:
    match = re.search(rf"{label}\s+(\d+(?:\.\d+)?)", text)
    if not match:
        return None
    return float(match.group(1))


def _extract_number_before(text: str, label: str, default: float) -> float:
    match = re.search(rf"(\d+(?:\.\d+)?)\s+{re.escape(label)}", text)
    if not match:
        return default
    return float(match.group(1))


def _render_spec_markdown(spec: EngineeringSpec) -> str:
    lines = [
        "# Engineering Specification",
        "",
        "Use this specification as the source of truth. Do not generate CadQuery from `prompt.md` directly.",
        "",
        f"- Object: {spec.object_type}",
        f"- Material: {spec.material}",
        f"- Printer: {spec.printer_process}",
        f"- Wall thickness: {spec.wall_thickness_mm} mm",
        f"- Minimum feature size: {spec.minimum_feature_size_mm} mm",
        f"- Fillet: {spec.fillet_mm} mm",
        f"- Chamfer: {spec.chamfer_mm} mm",
        f"- Support free: {spec.support_free}",
        f"- Export: {', '.join(spec.export_formats)}",
        "",
        "## Functional Requirements",
    ]
    lines.extend(f"- {item}" for item in spec.functional_requirements)
    return "\n".join(lines) + "\n"


def _render_cadquery_prompt(spec: EngineeringSpec, packs: list[KnowledgePack]) -> str:
    rules = [rule for pack in packs for rule in pack.rules]
    lines = [
        "# CadQuery Prompt",
        "",
        "Generate CadQuery code only from `artifacts/engineering_spec.json` and this prompt.",
        "Do not generate CadQuery directly from the raw user prompt.",
        "",
        f"Create a parametric {spec.object_type} for {spec.material} {spec.printer_process} printing.",
        "",
        "## Required CAD Rules",
        "- Export both STEP and STL.",
        "- Apply fillets and chamfers to reduce sharp edges.",
        "- Keep geometry watertight and manifold.",
    ]
    lines.extend(f"- {rule}" for rule in rules)
    return "\n".join(lines) + "\n"
```

- [ ] **Step 5: Verify CAD tests pass**

Run:

```powershell
python -m pytest tests/backend/test_cad_pipeline.py -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

Run:

```powershell
git add src/agents/cad tests/backend/test_cad_pipeline.py
git commit -m "feat: add cad engineering spec pipeline"
```

---

### Task 6: Backend Job Folder Integration

**Files:**
- Modify: `backend/app/schemas/jobs.py`
- Modify: `backend/app/services/workspace.py`
- Modify: `tests/backend/test_workspace.py`

**Interfaces:**
- Consumes: `compose_pipeline_plan(request: PipelineRequest) -> PipelinePlan`.
- Produces: `job.json["pipeline_plan"]`.
- Produces: intermediate files under each job's `artifacts/`.
- Produces: `JobResponse.pipeline_plan`.
- Produces: `workspace.md` Pipeline Plan section.

- [ ] **Step 1: Add failing workspace tests**

Append to `tests/backend/test_workspace.py`. The file already imports `json`, `Path`, `patch`, and `WorkspaceManager`, so add only these test functions:

```python
def test_create_job_writes_pipeline_plan_for_cad(tmp_jobs_root: Path) -> None:
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Phone stand for PLA, height 120 mm, support free",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    job_data = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))

    assert job_data["pipeline_plan"]["pipeline"] == "parametric_cad"
    assert (job_dir / "artifacts" / "engineering_spec.json").exists()
    assert (job_dir / "artifacts" / "cadquery_prompt.md").exists()
    assert job.pipeline_plan is not None


def test_create_job_writes_pipeline_plan_for_character(tmp_jobs_root: Path) -> None:
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Cute chibi doctor graduation character mug topper",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    job_data = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))

    assert job_data["pipeline_plan"]["pipeline"] == "organic_character"
    assert (job_dir / "artifacts" / "enhanced_prompt.json").exists()
    assert (job_dir / "artifacts" / "enhanced_prompt.md").exists()


def test_workspace_md_forbids_raw_prompt_execution(tmp_jobs_root: Path) -> None:
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Phone stand for PLA",
                engine_mode="auto",
            )
        )

    assert "Pipeline Plan" in job.workspace_md
    assert "Do not generate from `prompt.md` directly." in job.workspace_md
    assert "artifacts/engineering_spec.json" in job.workspace_md
```

If `Path` and `json` are already imported in `tests/backend/test_workspace.py`, add only the missing import.

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_workspace.py -v
```

Expected: fail because `pipeline_plan` is not yet written.

- [ ] **Step 3: Add `pipeline_plan` to the job schema**

Modify `backend/app/schemas/jobs.py` inside `JobResponse`:

```python
    pipeline_plan: dict[str, object] | None = Field(
        default=None,
        description="Pipeline routing, intermediate artifacts, knowledge references, and validation policy.",
    )
```

- [ ] **Step 4: Import pipeline planning in workspace service**

Modify imports in `backend/app/services/workspace.py`:

```python
from src.shared.models import PipelineRequest
from src.shared.router import compose_pipeline_plan
```

- [ ] **Step 5: Extend workspace markdown template**

Modify `_WORKSPACE_TEMPLATE` in `backend/app/services/workspace.py` by adding this section before `## User Prompt`:

```markdown
## Pipeline Plan

| Field | Value |
|---|---|
| Pipeline | {pipeline} |
| Route Confidence | {route_confidence} |
| Route Reason | {route_reason} |
| Intermediate Artifacts | {intermediate_artifacts} |

Do not generate from `prompt.md` directly. Use the intermediate artifacts listed above as the execution source.
```

Update `_build_workspace_md(...)` parameters with:

```python
    pipeline: str = "unplanned",
    route_confidence: str = "0.00",
    route_reason: str = "pipeline plan not available",
    intermediate_artifacts: list[str] | None = None,
```

Inside `_build_workspace_md(...)`, add:

```python
    artifact_list = intermediate_artifacts or []
    artifact_display = "\n".join(f"<br>`{path}`" for path in artifact_list) or "_None_"
```

Pass these values into `_WORKSPACE_TEMPLATE.format(...)`:

```python
        pipeline=pipeline,
        route_confidence=route_confidence,
        route_reason=route_reason,
        intermediate_artifacts=artifact_display,
```

- [ ] **Step 6: Compose and write pipeline artifacts in `create_job`**

In `WorkspaceManager.create_job`, after expected outputs are determined and before `job_data` is built, add:

```python
        pipeline_request = PipelineRequest(
            prompt=payload.prompt,
            additional_instructions=payload.additional_instructions,
            requested_engine=payload.engine_mode,
            quality=payload.quality,
            selected_skill=payload.selected_skill,
        )
        pipeline_plan = compose_pipeline_plan(pipeline_request)
        for artifact in pipeline_plan.intermediate_artifacts:
            artifact_path = job_dir / artifact.path
            artifact_path.parent.mkdir(parents=True, exist_ok=True)
            artifact_path.write_text(artifact.content, encoding="utf-8")
```

In `job_data`, set selected and planned fields:

```python
            "selected_engine": pipeline_plan.selected_engine,
            "selected_skill": pipeline_plan.selected_skill,
            "pipeline_plan": pipeline_plan.to_job_metadata(),
```

In the `workspace_content = _build_workspace_md(...)` call, pass:

```python
            pipeline=pipeline_plan.pipeline,
            route_confidence=f"{pipeline_plan.route_confidence:.2f}",
            route_reason=pipeline_plan.route_reason,
            intermediate_artifacts=[
                artifact.path for artifact in pipeline_plan.intermediate_artifacts
            ],
```

In the returned `JobResponse`, set:

```python
            selected_engine=pipeline_plan.selected_engine,
            selected_skill=pipeline_plan.selected_skill,
            pipeline_plan=pipeline_plan.to_job_metadata(),
```

- [ ] **Step 7: Load `pipeline_plan` in `get_job`**

In `WorkspaceManager.get_job`, add to the returned `JobResponse`:

```python
            pipeline_plan=data.get("pipeline_plan"),
```

- [ ] **Step 8: Verify workspace tests pass**

Run:

```powershell
python -m pytest tests/backend/test_workspace.py -v
```

Expected: all tests pass.

- [ ] **Step 9: Run full validation**

Run:

```powershell
python -m pytest tests/backend/ -v
ruff check backend/ tests/ src/
mypy backend/ src/ --explicit-package-bases
cd frontend
npx tsc --noEmit
```

Expected:

- pytest passes.
- ruff passes.
- mypy reports no issues.
- `npx tsc --noEmit` exits with code 0.

- [ ] **Step 10: Commit**

Run:

```powershell
git add backend/app/schemas/jobs.py backend/app/services/workspace.py tests/backend/test_workspace.py
git commit -m "feat: integrate pipeline plans into jobs"
```

---

## Final Verification

- [ ] Run the full backend and frontend verification commands:

```powershell
python -m pytest tests/backend/ -v
ruff check backend/ tests/ src/
mypy backend/ src/ --explicit-package-bases
cd frontend
npx tsc --noEmit
```

- [ ] Confirm `git status --short --branch` shows a clean branch after commits.
- [ ] Push the completed milestone:

```powershell
git push
```

## Self-Review Notes

Spec coverage:

- Routing to exactly one pipeline is implemented in Task 3.
- Shared JSON knowledge is implemented in Task 2.
- Character enhanced prompts are implemented in Task 4.
- CAD engineering specifications are implemented in Task 5.
- Printability and quality-loop policy are implemented in Task 1 and attached in Tasks 4-6.
- Job folder artifacts and `pipeline_plan` metadata are implemented in Task 6.
- Raw-prompt safeguards are tested in Task 6.

Type consistency:

- `PipelineRequest.requested_engine` matches existing `JobCreate.engine_mode` values.
- `PipelinePlan.selected_engine` matches existing `JobResponse.selected_engine` values except `auto`, which is intentionally resolved to `cadquery` or `blender`.
- `PipelinePlan.to_job_metadata()` strips artifact content before `job.json` storage.
