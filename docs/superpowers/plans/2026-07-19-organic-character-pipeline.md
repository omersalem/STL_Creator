# Organic Character Pipeline MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deepen the Organic Character pipeline so character jobs produce structured prompt intelligence, Hunyuan-ready prompts, Blender cleanup artifacts, selected Blender skills, and richer character knowledge references without running Hunyuan3D or Blender locally.

**Architecture:** Keep `src/agents/character/pipeline.py` as the plugin entry point and split character concerns into `intent.py`, `libraries.py`, `prompt.py`, and `composer.py`. The backend job flow remains unchanged except for receiving richer `PipelinePlan` metadata and extra artifacts from the character plugin.

**Tech Stack:** Python 3.12+, Pydantic, JSON knowledge packs, Markdown Blender skill docs, pytest, ruff, mypy, existing FastAPI backend and React frontend.

---

## Global Constraints

- Do not run Hunyuan3D locally in this milestone.
- Do not run Blender or `bpy` locally in this milestone.
- Do not generate final STL, OBJ, GLB, or blend files inside the backend.
- Do not add background workers, queues, databases, or cloud services.
- Do not change the frontend workflow unless required by backend compatibility.
- Do not replace the existing `WorkspaceManager` job-folder architecture.
- Always rewrite prompts before Hunyuan3D instructions.
- `artifacts/hunyuan_prompt.md` must be generated from structured prompt intelligence, never from the raw prompt.
- Existing CAD behavior, backend tests, ruff, mypy, and frontend TypeScript checks must pass.

---

## File Structure

- Modify `src/shared/models.py`: extend `EnhancedPrompt` with character role, styles, use case, prompt profiles, selected Blender skills, and assumptions.
- Create `src/agents/character/intent.py`: deterministic role/style/use-case classification and prompt signal extraction.
- Create `src/agents/character/libraries.py`: selects character knowledge packs and Blender skill docs.
- Create `src/agents/character/prompt.py`: builds and improves a structured `EnhancedPrompt`.
- Create `src/agents/character/composer.py`: renders `enhanced_prompt.md`, `hunyuan_prompt.md`, `blender_cleanup_plan.md`, and `printability_checklist.md`.
- Modify `src/agents/character/pipeline.py`: orchestrates intent, libraries, prompt builder, skill fallback, artifacts, metadata, and warnings.
- Add or enrich `knowledge/characters/*.json`, `knowledge/faces/*.json`, `knowledge/hair/*.json`, `knowledge/clothes/*.json`, `knowledge/poses/*.json`, `knowledge/styles/*.json`.
- Add `skills/blender/*.md`: reusable Blender skill docs for character building and cleanup.
- Modify `tests/backend/test_character_pipeline.py`: integration-level character plugin expectations.
- Create `tests/backend/test_character_intent.py`: role/style/use-case classifier tests.
- Create `tests/backend/test_character_libraries.py`: knowledge and Blender skill selection tests.
- Create `tests/backend/test_character_prompt.py`: prompt-builder and raw-prompt safeguard tests.
- Create `tests/backend/test_character_composer.py`: markdown artifact rendering tests.
- Create `tests/backend/test_character_assets.py`: knowledge pack and skill-doc asset tests.
- Modify `tests/backend/test_workspace.py`: representative character job artifact assertions.

---

### Task 1: Extend EnhancedPrompt Model

**Files:**
- Modify: `src/shared/models.py`
- Create: `tests/backend/test_character_prompt.py`
- Modify: `tests/backend/test_pipeline_models.py`

**Interfaces:**
- Produces: `EnhancedPrompt.hunyuan_prompt: str`
- Produces: `EnhancedPrompt.role: str`
- Produces: `EnhancedPrompt.role_modifiers: list[str]`
- Produces: `EnhancedPrompt.styles: list[str]`
- Produces: `EnhancedPrompt.use_case: str`
- Produces: `EnhancedPrompt.pose: str`
- Produces: `EnhancedPrompt.face_profile: str`
- Produces: `EnhancedPrompt.hair_profile: str`
- Produces: `EnhancedPrompt.clothing_profile: str`
- Produces: `EnhancedPrompt.accessories: list[str]`
- Produces: `EnhancedPrompt.selected_blender_skills: list[str]`
- Produces: `EnhancedPrompt.assumptions: list[str]`

- [ ] **Step 1: Write the failing model tests**

Create `tests/backend/test_character_prompt.py`:

```python
from src.shared.models import EnhancedPrompt


def test_enhanced_prompt_supports_character_mvp_fields() -> None:
    prompt = EnhancedPrompt(
        intent_summary="doctor chibi mug topper",
        rewritten_prompt="Create a printable chibi doctor character.",
        hunyuan_prompt="Stylized chibi doctor figure with stable base.",
        role="doctor",
        role_modifiers=["graduation"],
        styles=["chibi", "cute"],
        use_case="mug_topper",
        pose="stable standing pose on integrated round base",
        face_profile="large friendly eyes and simple smile",
        hair_profile="chunky merged hair locks",
        clothing_profile="simplified lab coat",
        accessories=["stethoscope"],
        applied_styles=["Chibi Style", "Cute Style"],
        applied_libraries=["character_doctor"],
        selected_blender_skills=["blender/character_builder.md"],
        printability_constraints=["Generate a watertight mesh."],
        negative_constraints=["No floating disconnected parts."],
        assumptions=[],
    )

    payload = prompt.model_dump()

    assert payload["role"] == "doctor"
    assert payload["styles"] == ["chibi", "cute"]
    assert payload["use_case"] == "mug_topper"
    assert payload["selected_blender_skills"] == ["blender/character_builder.md"]
```

Append to `tests/backend/test_pipeline_models.py`:

```python
def test_pipeline_plan_metadata_supports_character_subtype_and_skills() -> None:
    artifact = IntermediateArtifact(
        path="artifacts/enhanced_prompt.json",
        kind="enhanced_prompt",
        format="json",
        role="execution_source",
        content='{"role": "doctor"}',
    )
    plan = PipelinePlan(
        pipeline="organic_character",
        route_confidence=0.95,
        route_reason="matched character role keyword: doctor",
        requested_engine="auto",
        selected_engine="blender",
        selected_skill="blender/generate_character.md",
        selected_subtype="doctor",
        supporting_skills=["blender/character_builder.md"],
        intermediate_artifacts=[artifact],
        knowledge_references=["character_doctor"],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=[],
    )

    payload = plan.to_job_metadata()

    assert payload["selected_subtype"] == "doctor"
    assert payload["supporting_skills"] == ["blender/character_builder.md"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_prompt.py tests/backend/test_pipeline_models.py -v
```

Expected: fail because `EnhancedPrompt` does not yet expose the new character fields.

- [ ] **Step 3: Extend `EnhancedPrompt`**

Modify `src/shared/models.py` inside `EnhancedPrompt`:

```python
    hunyuan_prompt: str = ""
    role: str = "character"
    role_modifiers: list[str] = Field(default_factory=list)
    styles: list[str] = Field(default_factory=list)
    use_case: str = "figurine"
    pose: str = "stable standing pose on integrated base"
    face_profile: str = "simple friendly face"
    hair_profile: str = "chunky printable hair"
    clothing_profile: str = "simplified printable clothing"
    accessories: list[str] = Field(default_factory=list)
    selected_blender_skills: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
```

Do not change existing field names or defaults used by current tests.

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_prompt.py tests/backend/test_pipeline_models.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/shared/models.py tests/backend/test_character_prompt.py tests/backend/test_pipeline_models.py
git commit -m "feat: extend character prompt model"
```

---

### Task 2: Character Intent Analyzer

**Files:**
- Create: `src/agents/character/intent.py`
- Create: `tests/backend/test_character_intent.py`

**Interfaces:**
- Produces: `CharacterIntent` Pydantic model with `role`, `role_modifiers`, `styles`, `use_case`, `pose`, `face_profile`, `hair_profile`, `clothing_profile`, `accessories`, `matched_terms`, and `assumptions`.
- Produces: `analyze_character_intent(prompt: str, additional: str = "") -> CharacterIntent`.

- [ ] **Step 1: Write failing intent tests**

Create `tests/backend/test_character_intent.py`:

```python
from src.agents.character.intent import analyze_character_intent


def test_classifies_character_roles() -> None:
    examples = {
        "doctor character with stethoscope": "doctor",
        "engineer chibi holding wrench": "engineer",
        "teacher holding a book": "teacher",
        "graduation figure with cap and diploma": "graduation",
        "friendly cartoon person": "character",
    }

    for prompt, expected in examples.items():
        intent = analyze_character_intent(prompt)
        assert intent.role == expected


def test_doctor_wins_over_graduation_modifier() -> None:
    intent = analyze_character_intent("cute chibi doctor graduation mug topper")

    assert intent.role == "doctor"
    assert "graduation" in intent.role_modifiers
    assert intent.styles == ["chibi", "cute"]
    assert intent.use_case == "mug_topper"


def test_detects_styles_and_defaults_when_missing() -> None:
    styled = analyze_character_intent("polymer clay anime engineer")
    defaulted = analyze_character_intent("friendly printable person")

    assert styled.styles == ["polymer_clay", "anime"]
    assert defaulted.styles == ["cute", "cartoon"]
    assert any("No explicit style" in assumption for assumption in defaulted.assumptions)


def test_detects_use_cases_and_prompt_profiles() -> None:
    intent = analyze_character_intent(
        "teacher cake topper with glasses and book",
        "stable seated pose, curly hair, cardigan",
    )

    assert intent.use_case == "cake_topper"
    assert intent.pose == "stable seated pose"
    assert intent.face_profile == "glasses and friendly simple face"
    assert intent.hair_profile == "curly chunky printable hair"
    assert intent.clothing_profile == "cardigan"
    assert "book" in intent.accessories
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_intent.py -v
```

Expected: fail because `src.agents.character.intent` does not exist.

- [ ] **Step 3: Implement intent analyzer**

Create `src/agents/character/intent.py`:

```python
"""Deterministic character intent analysis."""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

ROLE_RULES = [
    ("doctor", r"\b(doctor|physician|nurse|medical)\b"),
    ("engineer", r"\b(engineer|engineering|hard hat|wrench)\b"),
    ("teacher", r"\b(teacher|classroom|book|pencil)\b"),
    ("graduation", r"\b(graduation|graduate|cap and gown|diploma)\b"),
]

STYLE_RULES = [
    ("polymer_clay", r"\b(polymer clay|clay)\b"),
    ("chibi", r"\bchibi\b"),
    ("anime", r"\banime\b"),
    ("cute", r"\bcute\b"),
    ("cartoon", r"\bcartoon\b"),
]

USE_CASE_RULES = [
    ("mug_topper", r"\b(mug topper|mug-topper)\b"),
    ("cake_topper", r"\b(cake topper|cake-topper)\b"),
    ("miniature", r"\b(miniature|mini)\b"),
    ("display_figure", r"\b(display figure|display figurine)\b"),
    ("figurine", r"\b(figurine|figure|character|person)\b"),
]


class CharacterIntent(BaseModel):
    role: str = "character"
    role_modifiers: list[str] = Field(default_factory=list)
    styles: list[str] = Field(default_factory=list)
    use_case: str = "figurine"
    pose: str = "stable standing pose on integrated base"
    face_profile: str = "large friendly eyes and simple smile"
    hair_profile: str = "chunky merged printable hair locks"
    clothing_profile: str = "simplified printable outfit"
    accessories: list[str] = Field(default_factory=list)
    matched_terms: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


def analyze_character_intent(prompt: str, additional: str = "") -> CharacterIntent:
    text = f"{prompt} {additional}".strip()
    lowered = text.lower()
    role, role_modifiers, role_terms = _detect_role(lowered)
    styles, style_terms, style_assumptions = _detect_styles(lowered)
    use_case, use_case_terms = _detect_use_case(lowered)

    assumptions = list(style_assumptions)
    if role == "character" and not role_terms:
        assumptions.append("No explicit role matched; using generic character defaults.")

    return CharacterIntent(
        role=role,
        role_modifiers=role_modifiers,
        styles=styles,
        use_case=use_case,
        pose=_detect_pose(lowered),
        face_profile=_detect_face(lowered),
        hair_profile=_detect_hair(lowered),
        clothing_profile=_detect_clothing(lowered),
        accessories=_detect_accessories(lowered),
        matched_terms=role_terms + style_terms + use_case_terms,
        assumptions=assumptions,
    )


def _detect_role(text: str) -> tuple[str, list[str], list[str]]:
    matches: list[tuple[str, str]] = []
    for role, pattern in ROLE_RULES:
        match = re.search(pattern, text)
        if match:
            matches.append((role, match.group(0)))

    if not matches:
        return "character", [], []

    role = next((candidate for candidate, _ in matches if candidate != "graduation"), matches[0][0])
    modifiers = [candidate for candidate, _ in matches if candidate != role]
    return role, modifiers, [term for _, term in matches]


def _detect_styles(text: str) -> tuple[list[str], list[str], list[str]]:
    styles: list[str] = []
    terms: list[str] = []
    for style, pattern in STYLE_RULES:
        match = re.search(pattern, text)
        if match:
            styles.append(style)
            terms.append(match.group(0))
    if styles:
        return styles, terms, []
    return ["cute", "cartoon"], [], ["No explicit style matched; using cute cartoon defaults."]


def _detect_use_case(text: str) -> tuple[str, list[str]]:
    for use_case, pattern in USE_CASE_RULES:
        match = re.search(pattern, text)
        if match:
            return use_case, [match.group(0)]
    return "figurine", []


def _detect_pose(text: str) -> str:
    if "seated" in text or "sitting" in text:
        return "stable seated pose"
    if "wide stance" in text:
        return "wide stable stance"
    return "stable standing pose on integrated base"


def _detect_face(text: str) -> str:
    if "glasses" in text:
        return "glasses and friendly simple face"
    return "large friendly eyes and simple smile"


def _detect_hair(text: str) -> str:
    if "curly hair" in text:
        return "curly chunky printable hair"
    return "chunky merged printable hair locks"


def _detect_clothing(text: str) -> str:
    for clothing in ("lab coat", "safety vest", "cardigan", "graduation gown"):
        if clothing in text:
            return clothing
    return "simplified printable outfit"


def _detect_accessories(text: str) -> list[str]:
    accessories: list[str] = []
    for item in ("stethoscope", "wrench", "book", "pencil", "diploma", "glasses"):
        if item in text:
            accessories.append(item)
    return accessories
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_intent.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/intent.py tests/backend/test_character_intent.py
git commit -m "feat: add character intent analyzer"
```

---

### Task 3: Character Library And Blender Skill Selection

**Files:**
- Create: `src/agents/character/libraries.py`
- Create: `tests/backend/test_character_libraries.py`

**Interfaces:**
- Produces: `CharacterLibrarySelection(packs, primary_skill, supporting_skills, warnings)`.
- Produces: `select_character_libraries(intent, knowledge, requested_skill=None, project_root=None)`.

- [ ] **Step 1: Write failing library tests**

Create `tests/backend/test_character_libraries.py`:

```python
from pathlib import Path

from src.agents.character.intent import analyze_character_intent
from src.agents.character.libraries import SUPPORTING_BLENDER_SKILLS, select_character_libraries
from src.shared.knowledge import load_default_knowledge


def test_selects_role_style_and_printability_libraries() -> None:
    intent = analyze_character_intent("cute chibi doctor graduation mug topper")

    selection = select_character_libraries(intent, load_default_knowledge())
    references = [pack.id for pack in selection.packs]

    assert "character_doctor" in references
    assert "character_graduation" in references
    assert "style_chibi" in references
    assert "style_cute" in references
    assert "pose_stable" in references
    assert "hair_printable" in references
    assert "face_cute" in references
    assert selection.primary_skill == "blender/generate_character.md"
    assert "blender/character_builder.md" in selection.supporting_skills


def test_missing_requested_blender_skill_falls_back(tmp_path: Path) -> None:
    existing = tmp_path / "skills" / "blender" / "generate_character.md"
    existing.parent.mkdir(parents=True)
    existing.write_text("# Character", encoding="utf-8")
    for skill in SUPPORTING_BLENDER_SKILLS:
        path = tmp_path / "skills" / skill
        path.write_text("# Skill", encoding="utf-8")

    intent = analyze_character_intent("teacher character")
    selection = select_character_libraries(
        intent,
        load_default_knowledge(),
        requested_skill="blender/missing.md",
        project_root=tmp_path,
    )

    assert selection.primary_skill == "blender/generate_character.md"
    assert any("Missing requested Blender skill" in warning for warning in selection.warnings)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_libraries.py -v
```

Expected: fail because `src.agents.character.libraries` does not exist.

- [ ] **Step 3: Implement library selection**

Create `src/agents/character/libraries.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_libraries.py -v
```

Expected: pass after Task 3 implementation. These tests must not depend on real repository skill docs yet; `project_root=None` returns the declared supporting skill list, and the fallback test creates its own temporary skill docs.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/libraries.py tests/backend/test_character_libraries.py
git commit -m "feat: select character libraries"
```

---

### Task 4: Character Prompt Builder

**Files:**
- Create: `src/agents/character/prompt.py`
- Modify: `tests/backend/test_character_prompt.py`

**Interfaces:**
- Produces: `build_enhanced_prompt(intent, selection) -> EnhancedPrompt`.
- The returned `EnhancedPrompt.rewritten_prompt` and `EnhancedPrompt.hunyuan_prompt` must not contain the raw user prompt verbatim.

- [ ] **Step 1: Add failing prompt-builder tests**

Append to `tests/backend/test_character_prompt.py`:

```python
from src.agents.character.intent import analyze_character_intent
from src.agents.character.libraries import select_character_libraries
from src.agents.character.prompt import build_enhanced_prompt
from src.shared.knowledge import load_default_knowledge


def test_builds_hunyuan_prompt_without_raw_prompt_verbatim() -> None:
    raw = "Cute anime engineer character"
    intent = analyze_character_intent(raw)
    selection = select_character_libraries(intent, load_default_knowledge())

    enhanced = build_enhanced_prompt(intent, selection, raw)

    assert raw not in enhanced.rewritten_prompt
    assert raw not in enhanced.hunyuan_prompt
    assert enhanced.role == "engineer"
    assert "anime" in enhanced.styles
    assert "engineer" in enhanced.hunyuan_prompt.lower()
    assert "printable" in enhanced.hunyuan_prompt.lower()
    assert "watertight" in " ".join(enhanced.printability_constraints).lower()


def test_prompt_builder_records_defaults_and_selected_skills() -> None:
    raw = "friendly printable person"
    intent = analyze_character_intent(raw)
    selection = select_character_libraries(intent, load_default_knowledge())

    enhanced = build_enhanced_prompt(intent, selection, raw)

    assert enhanced.role == "character"
    assert enhanced.styles == ["cute", "cartoon"]
    assert enhanced.selected_blender_skills == selection.supporting_skills
    assert enhanced.assumptions
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_prompt.py -v
```

Expected: fail because `src.agents.character.prompt` does not exist.

- [ ] **Step 3: Implement prompt builder**

Create `src/agents/character/prompt.py`:

```python
"""Prompt intelligence for organic character jobs."""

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
    role_phrase = _role_phrase(intent)
    style_phrase = ", ".join(intent.styles)
    accessory_phrase = _accessory_phrase(intent.accessories)

    rewritten = (
        f"Create a {style_phrase} {role_phrase} designed as a 3D-printable "
        f"{intent.use_case}. Use {intent.pose}, {intent.face_profile}, "
        f"{intent.hair_profile}, and {intent.clothing_profile}. "
        f"{accessory_phrase} Use simplified readable forms, merged details, "
        "soft rounded surfaces, thick fragile features, and stable base contact."
    )
    hunyuan = _improve_hunyuan_prompt(
        (
            f"Stylized {role_phrase}, {style_phrase} visual language, {intent.use_case}, "
            f"{intent.pose}, {intent.face_profile}, {intent.hair_profile}, "
            f"{intent.clothing_profile}, {accessory_phrase} 3D printable character, "
            "watertight friendly miniature, thick accessories, rounded forms, stable base."
        )
    )

    return EnhancedPrompt(
        intent_summary=_summarize_intent(intent),
        rewritten_prompt=rewritten,
        hunyuan_prompt=hunyuan,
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
        printability_constraints=[
            "Generate a watertight mesh.",
            "Avoid non-manifold geometry.",
            "Use minimum wall thickness of at least 0.8 mm.",
            "Use minimum feature size of at least 0.6 mm.",
            "Thicken hair, fingers, glasses, tassels, diplomas, tools, and accessories.",
            "Merge loose parts into the body or base.",
            "Prefer support-free geometry and stable base contact.",
            *rules,
        ],
        negative_constraints=[
            "No floating disconnected parts.",
            "No thin unsupported spikes.",
            "No open holes in the mesh.",
            "No raw prompt forwarding to Hunyuan3D.",
        ],
        assumptions=intent.assumptions,
    )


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
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_prompt.py -v
```

Expected: pass after Task 3 and Task 6 assets are present.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/prompt.py tests/backend/test_character_prompt.py
git commit -m "feat: build character prompts"
```

---

### Task 5: Character Artifact Composer

**Files:**
- Create: `src/agents/character/composer.py`
- Create: `tests/backend/test_character_composer.py`

**Interfaces:**
- Produces: `render_enhanced_prompt_markdown(enhanced) -> str`
- Produces: `render_hunyuan_prompt(enhanced) -> str`
- Produces: `render_blender_cleanup_plan(enhanced) -> str`
- Produces: `render_printability_checklist(enhanced) -> str`

- [ ] **Step 1: Write failing composer tests**

Create `tests/backend/test_character_composer.py`:

```python
from src.agents.character.composer import (
    render_blender_cleanup_plan,
    render_enhanced_prompt_markdown,
    render_hunyuan_prompt,
    render_printability_checklist,
)
from src.shared.models import EnhancedPrompt


def _prompt() -> EnhancedPrompt:
    return EnhancedPrompt(
        intent_summary="role=doctor; styles=chibi,cute; use_case=mug_topper",
        rewritten_prompt="Create a printable chibi doctor character.",
        hunyuan_prompt="Stylized chibi doctor character, watertight, stable base.",
        role="doctor",
        styles=["chibi", "cute"],
        use_case="mug_topper",
        pose="stable standing pose on integrated round base",
        face_profile="large friendly eyes and simple smile",
        hair_profile="chunky merged printable hair locks",
        clothing_profile="simplified lab coat",
        accessories=["stethoscope"],
        applied_libraries=["character_doctor", "style_chibi"],
        selected_blender_skills=["blender/character_builder.md", "blender/mesh_repair.md"],
        printability_constraints=["Generate a watertight mesh."],
        negative_constraints=["No floating disconnected parts."],
    )


def test_render_hunyuan_prompt_uses_enhanced_prompt_only() -> None:
    markdown = render_hunyuan_prompt(_prompt())

    assert "# Hunyuan3D Prompt" in markdown
    assert "Stylized chibi doctor" in markdown
    assert "Do not use `prompt.md` as the generation prompt." in markdown
    assert "watertight" in markdown.lower()


def test_render_blender_cleanup_plan_lists_skills_and_repairs() -> None:
    markdown = render_blender_cleanup_plan(_prompt())

    assert "# Blender Cleanup Plan" in markdown
    assert "blender/character_builder.md" in markdown
    assert "Repair holes and non-manifold edges." in markdown
    assert "Export final STL to `output/model.stl`." in markdown


def test_render_printability_checklist_contains_required_rules() -> None:
    markdown = render_printability_checklist(_prompt())

    assert "Watertight mesh" in markdown
    assert "Minimum wall thickness" in markdown
    assert "Merge loose parts" in markdown


def test_render_enhanced_prompt_markdown_summarizes_profiles() -> None:
    markdown = render_enhanced_prompt_markdown(_prompt())

    assert "Role: doctor" in markdown
    assert "Styles: chibi, cute" in markdown
    assert "Hair: chunky merged printable hair locks" in markdown
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_composer.py -v
```

Expected: fail because `src.agents.character.composer` does not exist.

- [ ] **Step 3: Implement composer**

Create `src/agents/character/composer.py`:

```python
"""Markdown artifact composition for character jobs."""

from __future__ import annotations

from src.shared.models import EnhancedPrompt


def render_enhanced_prompt_markdown(enhanced: EnhancedPrompt) -> str:
    lines = [
        "# Enhanced Character Prompt",
        "",
        "Use this artifact as the character pipeline source of truth.",
        "Do not generate from `prompt.md` directly.",
        "",
        f"- Role: {enhanced.role}",
        f"- Role modifiers: {', '.join(enhanced.role_modifiers) or 'None'}",
        f"- Styles: {', '.join(enhanced.styles)}",
        f"- Use case: {enhanced.use_case}",
        f"- Pose: {enhanced.pose}",
        f"- Face: {enhanced.face_profile}",
        f"- Hair: {enhanced.hair_profile}",
        f"- Clothes: {enhanced.clothing_profile}",
        f"- Accessories: {', '.join(enhanced.accessories) or 'None'}",
        "",
        "## Rewritten Prompt",
        "",
        enhanced.rewritten_prompt,
        "",
        "## Printability Constraints",
    ]
    lines.extend(f"- {item}" for item in enhanced.printability_constraints)
    lines.extend(["", "## Negative Constraints"])
    lines.extend(f"- {item}" for item in enhanced.negative_constraints)
    return "\n".join(lines) + "\n"


def render_hunyuan_prompt(enhanced: EnhancedPrompt) -> str:
    return "\n".join(
        [
            "# Hunyuan3D Prompt",
            "",
            "Use this prompt for Hunyuan3D generation.",
            "Do not use `prompt.md` as the generation prompt.",
            "",
            enhanced.hunyuan_prompt,
            "",
            "## Required Traits",
            f"- Role: {enhanced.role}",
            f"- Styles: {', '.join(enhanced.styles)}",
            f"- Use case: {enhanced.use_case}",
            f"- Pose: {enhanced.pose}",
            f"- Face: {enhanced.face_profile}",
            f"- Hair: {enhanced.hair_profile}",
            f"- Clothes: {enhanced.clothing_profile}",
            "",
        ]
    )


def render_blender_cleanup_plan(enhanced: EnhancedPrompt) -> str:
    lines = [
        "# Blender Cleanup Plan",
        "",
        "Use after Hunyuan3D mesh generation. Do not execute Blender in the backend.",
        "",
        "## Selected Blender Skills",
    ]
    lines.extend(f"- `{skill}`" for skill in enhanced.selected_blender_skills)
    lines.extend(
        [
            "",
            "## Cleanup Steps",
            "- Import generated mesh from `artifacts/`.",
            "- Merge loose character parts into printable solids.",
            "- Repair holes and non-manifold edges.",
            "- Thicken fragile details such as hair, fingers, glasses, tassels, diplomas, and tools.",
            "- Retopologize or decimate only as needed to preserve readable features.",
            "- Verify stable base contact for toppers and miniatures.",
            "- Export final STL to `output/model.stl`.",
            "",
        ]
    )
    return "\n".join(lines)


def render_printability_checklist(enhanced: EnhancedPrompt) -> str:
    lines = [
        "# Character Printability Checklist",
        "",
        "- Watertight mesh.",
        "- No non-manifold geometry.",
        "- Minimum wall thickness: 0.8 mm.",
        "- Minimum feature size: 0.6 mm.",
        "- Support-free if possible.",
        "- Rounded sharp edges.",
        "- Merge loose parts.",
        "- Stable pose or integrated base.",
        "",
        "## Prompt-Specific Constraints",
    ]
    lines.extend(f"- {item}" for item in enhanced.printability_constraints)
    return "\n".join(lines) + "\n"
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_composer.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/composer.py tests/backend/test_character_composer.py
git commit -m "feat: render character artifacts"
```

---

### Task 6: Character Knowledge Packs And Blender Skill Docs

**Files:**
- Add/modify: `knowledge/characters/*.json`
- Add/modify: `knowledge/faces/*.json`
- Add/modify: `knowledge/hair/*.json`
- Add/modify: `knowledge/clothes/*.json`
- Add/modify: `knowledge/poses/*.json`
- Add/modify: `knowledge/styles/*.json`
- Add: `skills/blender/*.md`
- Create: `tests/backend/test_character_assets.py`

**Interfaces:**
- Character knowledge packs must include structured MVP rule sections.
- Required role/style/library tags must exist.
- Required Blender skill docs must exist.

- [ ] **Step 1: Write failing asset tests**

Create `tests/backend/test_character_assets.py`:

```python
import json
from pathlib import Path

from src.agents.character.libraries import SUPPORTING_BLENDER_SKILLS


def test_required_blender_skill_docs_exist() -> None:
    assert Path("skills/blender/generate_character.md").exists()
    for skill in SUPPORTING_BLENDER_SKILLS:
        assert (Path("skills") / skill).exists(), f"Missing Blender skill doc: {skill}"


def test_character_knowledge_tags_cover_mvp_libraries() -> None:
    required_tags = {
        "doctor",
        "engineer",
        "teacher",
        "graduation",
        "polymer_clay",
        "chibi",
        "anime",
        "cute",
        "cartoon",
        "pose",
        "hair",
        "face",
        "clothes",
    }
    tags: set[str] = set()
    for directory in ["characters", "faces", "hair", "clothes", "poses", "styles"]:
        for path in Path("knowledge", directory).glob("*.json"):
            payload = json.loads(path.read_text(encoding="utf-8"))
            tags.update(payload["tags"])

    for tag in required_tags:
        assert tag in tags, f"Missing character knowledge tag: {tag}"


def test_character_knowledge_packs_include_mvp_sections() -> None:
    required_keys = {
        "default_assumptions",
        "prompt_features",
        "printability_hazards",
        "blender_cleanup_notes",
        "validation_notes",
    }
    for directory in ["characters", "faces", "hair", "clothes", "poses", "styles"]:
        for path in Path("knowledge", directory).glob("*.json"):
            payload = json.loads(path.read_text(encoding="utf-8"))
            missing = required_keys.difference(payload)
            assert not missing, f"{path} missing keys: {sorted(missing)}"
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_assets.py -v
```

Expected: fail for missing Blender skill docs or missing structured knowledge keys.

- [ ] **Step 3: Add or enrich character knowledge packs**

For every existing pack under `knowledge/characters`, `knowledge/faces`, `knowledge/hair`, `knowledge/clothes`, `knowledge/poses`, and `knowledge/styles`, preserve existing `id`, `name`, `category`, `tags`, `description`, `rules`, and `examples`, and add:

```json
{
  "default_assumptions": [
    "Use printable stylized defaults when the prompt omits details."
  ],
  "prompt_features": [
    "stable_base",
    "rounded_forms",
    "merged_accessories"
  ],
  "printability_hazards": [
    "Thin character details may fail on FDM printers."
  ],
  "blender_cleanup_notes": [
    "Merge loose parts, repair holes, and thicken fragile details."
  ],
  "validation_notes": [
    "Check watertightness, wall thickness, feature size, and stable base contact."
  ]
}
```

Ensure `knowledge/styles/polymer_clay.json` includes the tag `polymer_clay`.

- [ ] **Step 4: Add Blender skill docs**

For each missing file under `skills/blender/`, add a concise markdown doc with:

```markdown
# <Skill Name>

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Purpose

Operate on character artifacts generated by the Organic Character pipeline.

## Required Inputs

- `artifacts/enhanced_prompt.json`
- `artifacts/hunyuan_prompt.md`
- `artifacts/blender_cleanup_plan.md`

## Rules

- Do not generate from `prompt.md` directly.
- Follow character printability constraints from `artifacts/enhanced_prompt.json`.
- Keep character geometry watertight and manifold.
- Merge loose parts unless a multi-part character is explicitly requested.
- Export final STL to `output/model.stl` only after validation.
```

- [ ] **Step 5: Run asset tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_assets.py -v
```

Expected: pass.

- [ ] **Step 6: Commit**

```powershell
git add knowledge/characters knowledge/faces knowledge/hair knowledge/clothes knowledge/poses knowledge/styles skills/blender tests/backend/test_character_assets.py
git commit -m "feat: add character knowledge and blender skills"
```

---

### Task 7: Wire Character Pipeline To New Modules

**Files:**
- Modify: `src/agents/character/pipeline.py`
- Modify: `tests/backend/test_character_pipeline.py`

**Interfaces:**
- Consumes: `analyze_character_intent`, `select_character_libraries`, `build_enhanced_prompt`, and composer functions.
- Produces five character artifacts and richer `PipelinePlan` metadata.

- [ ] **Step 1: Add failing pipeline assertions**

Append to `tests/backend/test_character_pipeline.py`:

```python
def test_character_pipeline_writes_all_prompt_and_cleanup_artifacts() -> None:
    request = PipelineRequest(
        prompt="Cute chibi doctor graduation mug topper",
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
    paths = {artifact.path for artifact in plan.intermediate_artifacts}

    assert paths == {
        "artifacts/enhanced_prompt.json",
        "artifacts/enhanced_prompt.md",
        "artifacts/hunyuan_prompt.md",
        "artifacts/blender_cleanup_plan.md",
        "artifacts/printability_checklist.md",
    }
    assert plan.selected_subtype == "doctor"
    assert "blender/character_builder.md" in plan.supporting_skills
    assert any("character_doctor" == reference for reference in plan.knowledge_references)


def test_hunyuan_prompt_does_not_use_raw_prompt_verbatim() -> None:
    raw = "Cute anime engineer character"
    request = PipelineRequest(prompt=raw, requested_engine="auto", quality="balanced")
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.9,
        reason="matched character role keyword: engineer",
        selected_engine="blender",
        selected_skill="blender/generate_character.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    hunyuan = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/hunyuan_prompt.md"
    )

    assert raw not in hunyuan.content
    assert "Do not use `prompt.md` as the generation prompt." in hunyuan.content
    assert "engineer" in hunyuan.content.lower()


def test_missing_requested_blender_skill_falls_back() -> None:
    request = PipelineRequest(
        prompt="teacher character",
        requested_engine="auto",
        quality="balanced",
        selected_skill="blender/missing.md",
    )
    decision = RouteDecision(
        pipeline="organic_character",
        confidence=0.9,
        reason="matched character role keyword: teacher",
        selected_engine="blender",
        selected_skill="blender/missing.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    assert plan.selected_skill == "blender/generate_character.md"
    assert any("Missing requested Blender skill" in warning for warning in plan.warnings)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_pipeline.py -v
```

Expected: fail because `pipeline.py` still uses its internal simple builder and only writes two artifacts.

- [ ] **Step 3: Refactor `pipeline.py`**

Replace character pipeline internals so `compose_plan()`:

```python
from backend.app.core.config import BASE_DIR
from src.agents.character.composer import (
    render_blender_cleanup_plan,
    render_enhanced_prompt_markdown,
    render_hunyuan_prompt,
    render_printability_checklist,
)
from src.agents.character.intent import analyze_character_intent
from src.agents.character.libraries import select_character_libraries
from src.agents.character.prompt import build_enhanced_prompt

intent = analyze_character_intent(request.prompt, request.additional_instructions)
selection = select_character_libraries(
    intent,
    knowledge,
    requested_skill=request.selected_skill,
    project_root=BASE_DIR,
)
enhanced = build_enhanced_prompt(intent, selection, request.prompt)
```

Artifacts:

```python
IntermediateArtifact(
    path="artifacts/enhanced_prompt.json",
    kind="enhanced_prompt",
    format="json",
    role="execution_source",
    content=enhanced.model_dump_json(indent=2),
)
IntermediateArtifact(
    path="artifacts/enhanced_prompt.md",
    kind="enhanced_prompt",
    format="markdown",
    role="execution_source",
    content=render_enhanced_prompt_markdown(enhanced),
)
IntermediateArtifact(
    path="artifacts/hunyuan_prompt.md",
    kind="hunyuan_prompt",
    format="markdown",
    role="execution_source",
    content=render_hunyuan_prompt(enhanced),
)
IntermediateArtifact(
    path="artifacts/blender_cleanup_plan.md",
    kind="blender_cleanup_plan",
    format="markdown",
    role="execution_source",
    content=render_blender_cleanup_plan(enhanced),
)
IntermediateArtifact(
    path="artifacts/printability_checklist.md",
    kind="printability_checklist",
    format="markdown",
    role="supporting_context",
    content=render_printability_checklist(enhanced),
)
```

The returned `PipelinePlan` must set:

```python
selected_skill=selection.primary_skill,
selected_subtype=intent.role,
supporting_skills=selection.supporting_skills,
knowledge_references=[pack.id for pack in selection.packs],
warnings=selection.warnings,
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_pipeline.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/pipeline.py tests/backend/test_character_pipeline.py
git commit -m "feat: wire character pipeline modules"
```

---

### Task 8: Workspace Regression And Final Verification

**Files:**
- Modify: `tests/backend/test_workspace.py`

**Interfaces:**
- Workspace job creation must write all character artifacts and pipeline metadata.

- [ ] **Step 1: Add workspace regression assertions**

Append to `tests/backend/test_workspace.py`:

```python
def test_character_job_workspace_uses_prompt_intelligence_artifacts(tmp_jobs_root: Path) -> None:
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Cute chibi doctor graduation mug topper",
                additional_instructions="polymer clay style, stable base",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    enhanced = json.loads(
        (job_dir / "artifacts" / "enhanced_prompt.json").read_text(encoding="utf-8")
    )
    hunyuan_prompt = (
        job_dir / "artifacts" / "hunyuan_prompt.md"
    ).read_text(encoding="utf-8")

    assert job.selected_skill == "blender/generate_character.md"
    assert job.pipeline_plan is not None
    assert job.pipeline_plan["selected_subtype"] == "doctor"
    assert "blender/character_builder.md" in job.pipeline_plan["supporting_skills"]
    assert enhanced["role"] == "doctor"
    assert "chibi" in enhanced["styles"]
    assert (job_dir / "artifacts" / "blender_cleanup_plan.md").exists()
    assert (job_dir / "artifacts" / "printability_checklist.md").exists()
    assert "Do not use `prompt.md` as the generation prompt." in hunyuan_prompt
```

- [ ] **Step 2: Run workspace tests**

Run:

```powershell
python -m pytest tests/backend/test_workspace.py -v
```

Expected: pass after previous tasks.

- [ ] **Step 3: Run full verification**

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
- frontend TypeScript exits with code 0.

- [ ] **Step 4: Commit final regression test if changed**

```powershell
git add tests/backend/test_workspace.py
git commit -m "test: cover character job prompt artifacts"
```

If there are no changes after tests, skip this commit.

---

## Final Integration

- [ ] Confirm branch status:

```powershell
git status --short --branch
```

- [ ] Push the branch:

```powershell
git push -u origin codex/organic-character-pipeline
```

- [ ] Open a draft PR titled `Add organic character pipeline MVP`.

## Plan Review Notes

Spec coverage:

- Character intent classification is covered by Task 2.
- Enhanced prompt model expansion is covered by Task 1.
- Library and Blender skill selection are covered by Task 3.
- Prompt rewriting and Hunyuan prompt generation are covered by Task 4.
- Markdown artifact composition is covered by Task 5.
- Character knowledge and Blender skill docs are covered by Task 6.
- Character pipeline wiring is covered by Task 7.
- Job artifact regression is covered by Task 8.
- Local Hunyuan3D and Blender execution are intentionally excluded.
