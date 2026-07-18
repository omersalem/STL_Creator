# Parametric CAD Pipeline MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deepen the CAD pipeline so CAD jobs produce subtype-aware Engineering Specifications, object-specific skill selections, richer CadQuery prompts, and CAD knowledge/skill artifacts without running CadQuery locally.

**Architecture:** Keep `src/agents/cad/pipeline.py` as the plugin entry point and split CAD concerns into `intent.py`, `spec.py`, `skills.py`, and `composer.py`. The existing backend job creation flow remains unchanged except for receiving richer `PipelinePlan` metadata and artifacts from the CAD plugin. The work stays deterministic, JSON-backed, local-first, and test-driven.

**Tech Stack:** Python 3.12+, Pydantic, JSON knowledge packs, Markdown skill docs, pytest, ruff, mypy, existing FastAPI backend and React frontend.

---

## Global Constraints

- Do not run CadQuery locally in this milestone.
- Do not generate final STL, STEP, or Python files inside the backend.
- Do not add background workers, queues, databases, or cloud services.
- Do not change the frontend workflow unless required by backend compatibility.
- Do not replace the existing `WorkspaceManager` job-folder architecture.
- Always create an Engineering Specification before CadQuery instructions.
- `artifacts/cadquery_prompt.md` must instruct generation from `engineering_spec.json`, never from the raw prompt.
- Existing backend, ruff, mypy, and frontend TypeScript checks must pass.

---

## File Structure

- Modify `src/shared/models.py`: extend `EngineeringSpec` with CAD subtype, units, constraints, manufacturing notes, CAD features, risk flags, and assumptions.
- Create `src/agents/cad/intent.py`: deterministic subtype classification, confidence, and numeric/text extraction.
- Create `src/agents/cad/spec.py`: builds subtype-aware `EngineeringSpec` objects.
- Create `src/agents/cad/skills.py`: maps subtype to primary and supporting skills, validates fallback behavior.
- Create `src/agents/cad/composer.py`: renders `engineering_spec.md` and strict `cadquery_prompt.md`.
- Modify `src/agents/cad/pipeline.py`: orchestrates intent, spec, skill selection, knowledge references, artifacts, and warnings.
- Add `knowledge/cad_rules/*.json`: subtype packs for every supported CAD subtype.
- Add `skills/cadquery/*.md`: missing CAD skill docs and optimizer docs.
- Modify `tests/backend/test_cad_pipeline.py`: integration-level CAD plugin expectations.
- Create `tests/backend/test_cad_intent.py`: classification and extraction tests.
- Create `tests/backend/test_cad_spec.py`: Engineering Specification tests.
- Create `tests/backend/test_cad_skills.py`: subtype-to-skill mapping tests.
- Create `tests/backend/test_cad_composer.py`: prompt rendering and raw-prompt safeguard tests.
- Modify `tests/backend/test_workspace.py`: representative CAD job artifact assertions.

---

### Task 1: Extend EngineeringSpec Model

**Files:**
- Modify: `src/shared/models.py`
- Create: `tests/backend/test_cad_spec.py`
- Modify: `tests/backend/test_pipeline_models.py`

**Interfaces:**
- Produces: `EngineeringSpec.object_subtype: str`
- Produces: `EngineeringSpec.units: str`
- Produces: `EngineeringSpec.constraints: list[str]`
- Produces: `EngineeringSpec.manufacturing_notes: list[str]`
- Produces: `EngineeringSpec.cad_features: list[str]`
- Produces: `EngineeringSpec.risk_flags: list[str]`
- Produces: `EngineeringSpec.assumptions: list[str]`
- Produces: `PipelinePlan.selected_subtype: str | None`
- Produces: `PipelinePlan.supporting_skills: list[str]`

- [ ] **Step 1: Write the failing model test**

Create `tests/backend/test_cad_spec.py`:

```python
from src.shared.models import EngineeringSpec


def test_engineering_spec_supports_cad_mvp_fields() -> None:
    spec = EngineeringSpec(
        object_type="Phone Stand",
        object_subtype="phone_stand",
        units="mm",
        dimensions_mm={"height": 120.0, "viewing_angle_degrees": 65.0},
        constraints=["Generate from this Engineering Specification, not the raw prompt."],
        manufacturing_notes=["Use PLA/FDM-safe wall thickness."],
        cad_features=["rear_support", "front_lip", "fillets"],
        risk_flags=["Check tipping stability."],
        assumptions=[],
    )

    payload = spec.model_dump()

    assert payload["object_subtype"] == "phone_stand"
    assert payload["units"] == "mm"
    assert payload["cad_features"] == ["rear_support", "front_lip", "fillets"]
    assert payload["risk_flags"] == ["Check tipping stability."]
```

Append to `tests/backend/test_pipeline_models.py`:

```python
def test_pipeline_plan_metadata_includes_cad_subtype_and_supporting_skills() -> None:
    artifact = IntermediateArtifact(
        path="artifacts/engineering_spec.json",
        kind="engineering_spec",
        format="json",
        role="execution_source",
        content='{"object_subtype": "phone_stand"}',
    )
    plan = PipelinePlan(
        pipeline="parametric_cad",
        route_confidence=0.95,
        route_reason="matched CAD object keyword: phone stand",
        requested_engine="auto",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_phone_stand.md",
        selected_subtype="phone_stand",
        supporting_skills=["cadquery/fillet_optimizer.md"],
        intermediate_artifacts=[artifact],
        knowledge_references=["cad_phone_stand"],
        quality_loop=default_quality_loop(),
        validation_policy=default_validation_policy(),
        warnings=[],
    )

    payload = plan.to_job_metadata()

    assert payload["selected_subtype"] == "phone_stand"
    assert payload["supporting_skills"] == ["cadquery/fillet_optimizer.md"]
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
python -m pytest tests/backend/test_cad_spec.py -v
```

Expected: fail because `EngineeringSpec` does not yet define the new fields.

- [ ] **Step 3: Extend the model**

Modify `src/shared/models.py` inside `EngineeringSpec`:

```python
    object_subtype: str = "mechanical_part"
    units: str = "mm"
    constraints: list[str] = Field(default_factory=list)
    manufacturing_notes: list[str] = Field(default_factory=list)
    cad_features: list[str] = Field(default_factory=list)
    risk_flags: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
```

Modify `PipelinePlan` in `src/shared/models.py`:

```python
    selected_subtype: str | None = None
    supporting_skills: list[str] = Field(default_factory=list)
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```powershell
python -m pytest tests/backend/test_cad_spec.py tests/backend/test_pipeline_models.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/shared/models.py tests/backend/test_cad_spec.py tests/backend/test_pipeline_models.py
git commit -m "feat: extend cad engineering spec model"
```

---

### Task 2: CAD Intent Analyzer

**Files:**
- Create: `src/agents/cad/intent.py`
- Create: `tests/backend/test_cad_intent.py`

**Interfaces:**
- Produces: `CadIntent` Pydantic model with `object_subtype`, `object_type`, `confidence`, `dimensions_mm`, `text_value`, `material`, `printer_process`, `support_free`, `matched_terms`, and `assumptions`.
- Produces: `analyze_cad_intent(prompt: str, additional: str = "") -> CadIntent`.

- [ ] **Step 1: Write failing intent tests**

Create `tests/backend/test_cad_intent.py`:

```python
from src.agents.cad.intent import analyze_cad_intent


def test_classifies_supported_subtypes() -> None:
    examples = {
        "phone stand 120 mm height 65 degree viewing angle": "phone_stand",
        "storage box 80 mm wide": "box",
        "desk organizer with 4 compartments": "organizer",
        "name keychain for Omar": "keychain",
        "name plate that says Maya": "name_plate",
        "challenge coin with raised rim": "coin",
        "winner medal with embossed star": "medal",
        "photo frame 100 mm wide": "frame",
        "pencil holder": "holder",
        "heart cookie cutter": "cookie_cutter",
        "mug base topper": "mug_base",
        "display stand for a small figure": "display_stand",
        "parametric text saying hello": "parametric_text",
    }

    for prompt, expected in examples.items():
        intent = analyze_cad_intent(prompt)
        assert intent.object_subtype == expected


def test_specific_subtype_wins_over_generic_holder() -> None:
    intent = analyze_cad_intent("phone holder stand with a front lip")

    assert intent.object_subtype == "phone_stand"
    assert intent.confidence == "specific"


def test_generic_holder_and_fallback_confidence() -> None:
    holder = analyze_cad_intent("pencil holder")
    fallback = analyze_cad_intent("useful printable thing")

    assert holder.object_subtype == "holder"
    assert holder.confidence == "generic"
    assert fallback.object_subtype == "mechanical_part"
    assert fallback.confidence == "fallback"
    assert fallback.assumptions


def test_extracts_dimensions_and_text_values() -> None:
    intent = analyze_cad_intent(
        "phone stand height 120 mm viewing angle 65",
        "5 mm wall thickness, 2 mm fillet, 0.5 mm chamfer, PLA FDM support free",
    )
    text_intent = analyze_cad_intent("name plate that says Maya")
    box_intent = analyze_cad_intent("box width 80 mm depth 40 mm height 30 mm")
    keychain_intent = analyze_cad_intent("keychain length 70 mm radius 3 mm")
    cutter_intent = analyze_cad_intent("cookie cutter wall thickness 1.2 mm")

    assert intent.dimensions_mm["height"] == 120.0
    assert intent.dimensions_mm["viewing_angle_degrees"] == 65.0
    assert intent.dimensions_mm["wall_thickness"] == 5.0
    assert intent.dimensions_mm["fillet"] == 2.0
    assert intent.dimensions_mm["chamfer"] == 0.5
    assert intent.support_free is True
    assert text_intent.text_value == "Maya"
    assert box_intent.dimensions_mm["width"] == 80.0
    assert box_intent.dimensions_mm["depth"] == 40.0
    assert box_intent.dimensions_mm["height"] == 30.0
    assert keychain_intent.dimensions_mm["length"] == 70.0
    assert keychain_intent.dimensions_mm["radius"] == 3.0
    assert cutter_intent.dimensions_mm["wall_thickness"] == 1.2
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_cad_intent.py -v
```

Expected: fail because `src.agents.cad.intent` does not exist.

- [ ] **Step 3: Implement intent analyzer**

Create `src/agents/cad/intent.py`:

```python
"""Deterministic CAD intent analysis."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

CadConfidence = Literal["specific", "generic", "fallback"]

SUBTYPE_RULES: list[tuple[str, str, str, CadConfidence]] = [
    ("phone_stand", "Phone Stand", r"\b(phone\s+stand|phone\s+holder\s+stand)\b", "specific"),
    ("cookie_cutter", "Cookie Cutter", r"\b(cookie\s+cutter|pastry\s+cutter)\b", "specific"),
    ("display_stand", "Display Stand", r"\b(display\s+stand|figure\s+stand)\b", "specific"),
    ("mug_base", "Mug Base", r"\b(mug\s+base|mug\s+topper\s+base)\b", "specific"),
    ("name_plate", "Name Plate", r"\b(name\s+plate|desk\s+plate)\b", "specific"),
    ("parametric_text", "Parametric Text", r"\b(parametric\s+text|3d\s+text)\b", "specific"),
    ("organizer", "Organizer", r"\b(organizer|organiser|desk\s+organizer)\b", "specific"),
    ("keychain", "Keychain", r"\b(keychain|key\s+tag)\b", "specific"),
    ("medal", "Medal", r"\b(medal)\b", "specific"),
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
    assumptions = _assumptions(subtype, dimensions, confidence)

    return CadIntent(
        object_subtype=subtype,
        object_type=object_type,
        confidence=confidence,
        dimensions_mm=dimensions,
        text_value=text_value,
        material="PLA",
        printer_process="FDM",
        support_free="support free" in lowered or "support-free" in lowered,
        matched_terms=matched_terms,
        assumptions=assumptions,
    )


def _classify(text: str) -> tuple[str, str, CadConfidence, list[str]]:
    for subtype, label, pattern, confidence in SUBTYPE_RULES:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return subtype, label, confidence, [match.group(0)]
    return (
        "mechanical_part",
        "Mechanical Part",
        "fallback",
        [],
    )


def _extract_dimensions(text: str) -> dict[str, float | str]:
    dimensions: dict[str, float | str] = {}
    patterns = {
        "height": r"height\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "width": r"width\s+(\d+(?:\.\d+)?)\s*(?:mm)?|(\d+(?:\.\d+)?)\s*mm\s+wide",
        "depth": r"depth\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "length": r"length\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "diameter": r"diameter\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "radius": r"radius\s+(\d+(?:\.\d+)?)\s*(?:mm)?",
        "wall_thickness": r"(?:wall\s+thickness\s+(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*mm\s+wall\s+thickness|(\d+(?:\.\d+)?)\s*mm\s+thickness)",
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
    match = re.search(r"\b(?:says|text|name)\s+([A-Za-z0-9 _-]{1,40})", text)
    if not match:
        return None
    return match.group(1).strip()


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
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_cad_intent.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/cad/intent.py tests/backend/test_cad_intent.py
git commit -m "feat: add cad intent analyzer"
```

---

### Task 3: CAD Skill Mapping

**Files:**
- Create: `src/agents/cad/skills.py`
- Create: `tests/backend/test_cad_skills.py`

**Interfaces:**
- Produces: `CadSkillSelection(primary_skill: str, supporting_skills: list[str], warnings: list[str])`.
- Produces: `select_cad_skills(object_subtype: str, dimensions_mm: dict[str, float | str] | None = None, project_root: Path | None = None) -> CadSkillSelection`.

- [ ] **Step 1: Write failing skill mapping tests**

Create `tests/backend/test_cad_skills.py`:

```python
from pathlib import Path

from src.agents.cad.skills import select_cad_skills


def test_maps_every_supported_subtype_to_primary_skill() -> None:
    expected = {
        "phone_stand": "cadquery/generate_phone_stand.md",
        "box": "cadquery/generate_box.md",
        "organizer": "cadquery/generate_organizer.md",
        "keychain": "cadquery/generate_keychain.md",
        "name_plate": "cadquery/generate_name_plate.md",
        "coin": "cadquery/generate_coin.md",
        "medal": "cadquery/generate_medal.md",
        "frame": "cadquery/generate_frame.md",
        "holder": "cadquery/generate_holder.md",
        "cookie_cutter": "cadquery/generate_cookie_cutter.md",
        "mug_base": "cadquery/generate_mug_base.md",
        "display_stand": "cadquery/generate_display_stand.md",
        "parametric_text": "cadquery/generate_parametric_text.md",
        "mechanical_part": "cadquery/generate_parametric_part.md",
    }

    for subtype, primary_skill in expected.items():
        selection = select_cad_skills(subtype)
        assert selection.primary_skill == primary_skill


def test_adds_optimizer_supporting_skills_when_relevant() -> None:
    selection = select_cad_skills(
        "phone_stand",
        {"fillet": 2.0, "chamfer": 0.5},
    )

    assert "cadquery/fillet_optimizer.md" in selection.supporting_skills
    assert "cadquery/chamfer_optimizer.md" in selection.supporting_skills


def test_unknown_subtype_falls_back_to_parametric_part() -> None:
    selection = select_cad_skills("unknown")

    assert selection.primary_skill == "cadquery/generate_parametric_part.md"
    assert selection.warnings


def test_missing_skill_file_falls_back_to_parametric_part(tmp_path: Path) -> None:
    generic = tmp_path / "skills" / "cadquery" / "generate_parametric_part.md"
    generic.parent.mkdir(parents=True)
    generic.write_text("# Generic", encoding="utf-8")

    selection = select_cad_skills("phone_stand", project_root=tmp_path)

    assert selection.primary_skill == "cadquery/generate_parametric_part.md"
    assert any("Missing skill doc" in warning for warning in selection.warnings)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_cad_skills.py -v
```

Expected: fail because `src.agents.cad.skills` does not exist.

- [ ] **Step 3: Implement skill mapping**

Create `src/agents/cad/skills.py`:

```python
"""CadQuery skill selection for CAD object subtypes."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

PRIMARY_SKILLS = {
    "phone_stand": "cadquery/generate_phone_stand.md",
    "box": "cadquery/generate_box.md",
    "organizer": "cadquery/generate_organizer.md",
    "keychain": "cadquery/generate_keychain.md",
    "name_plate": "cadquery/generate_name_plate.md",
    "coin": "cadquery/generate_coin.md",
    "medal": "cadquery/generate_medal.md",
    "frame": "cadquery/generate_frame.md",
    "holder": "cadquery/generate_holder.md",
    "cookie_cutter": "cadquery/generate_cookie_cutter.md",
    "mug_base": "cadquery/generate_mug_base.md",
    "display_stand": "cadquery/generate_display_stand.md",
    "parametric_text": "cadquery/generate_parametric_text.md",
    "mechanical_part": "cadquery/generate_parametric_part.md",
}


class CadSkillSelection(BaseModel):
    primary_skill: str
    supporting_skills: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


def select_cad_skills(
    object_subtype: str,
    dimensions_mm: dict[str, float | str] | None = None,
    project_root: Path | None = None,
) -> CadSkillSelection:
    warnings: list[str] = []
    primary = PRIMARY_SKILLS.get(object_subtype)
    if primary is None:
        primary = PRIMARY_SKILLS["mechanical_part"]
        warnings.append(
            f"Unknown CAD subtype '{object_subtype}', using generic parametric part skill."
        )

    if project_root is not None and not (project_root / "skills" / primary).exists():
        warnings.append(f"Missing skill doc '{primary}', using generic parametric part skill.")
        primary = PRIMARY_SKILLS["mechanical_part"]

    dimensions = dimensions_mm or {}
    supporting: list[str] = []
    if "fillet" in dimensions:
        supporting.append("cadquery/fillet_optimizer.md")
    if "chamfer" in dimensions:
        supporting.append("cadquery/chamfer_optimizer.md")

    return CadSkillSelection(
        primary_skill=primary,
        supporting_skills=supporting,
        warnings=warnings,
    )
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_cad_skills.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/cad/skills.py tests/backend/test_cad_skills.py
git commit -m "feat: add cad skill mapping"
```

---

### Task 4: Subtype-Aware Engineering Spec Builder

**Files:**
- Create: `src/agents/cad/spec.py`
- Modify: `tests/backend/test_cad_spec.py`

**Interfaces:**
- Consumes: `CadIntent`.
- Produces: `build_engineering_spec(intent: CadIntent) -> EngineeringSpec`.

- [ ] **Step 1: Add failing builder tests**

Append to `tests/backend/test_cad_spec.py`:

```python
from src.agents.cad.intent import analyze_cad_intent
from src.agents.cad.spec import build_engineering_spec


def test_builds_phone_stand_spec_with_features_and_risks() -> None:
    intent = analyze_cad_intent(
        "phone stand height 120 mm viewing angle 65",
        "5 mm thickness, 2 mm fillet, support free",
    )

    spec = build_engineering_spec(intent)

    assert spec.object_type == "Phone Stand"
    assert spec.object_subtype == "phone_stand"
    assert "rear_support" in spec.cad_features
    assert "front_lip" in spec.cad_features
    assert "Check tipping stability." in spec.risk_flags
    assert spec.wall_thickness_mm == 5.0
    assert spec.fillet_mm == 2.0


def test_records_assumptions_when_dimensions_are_missing() -> None:
    intent = analyze_cad_intent("phone stand")

    spec = build_engineering_spec(intent)

    assert spec.assumptions
    assert any("Viewing angle" in assumption for assumption in spec.assumptions)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_cad_spec.py -v
```

Expected: fail because `src.agents.cad.spec` does not exist.

- [ ] **Step 3: Implement spec builder**

Create `src/agents/cad/spec.py`:

```python
"""Build Engineering Specifications from CAD intent."""

from __future__ import annotations

from src.agents.cad.intent import CadIntent
from src.shared.models import EngineeringSpec

FEATURES = {
    "phone_stand": ["rear_support", "front_lip", "fillets"],
    "box": ["outer_shell", "uniform_walls", "corner_fillets"],
    "organizer": ["base_tray", "compartments", "rounded_edges"],
    "keychain": ["reinforced_ring_hole", "raised_text", "rounded_edges"],
    "name_plate": ["base_plate", "raised_or_engraved_text", "chamfered_edges"],
    "coin": ["rim", "relief_face", "rounded_edge"],
    "medal": ["rim", "relief_face", "hanger_loop"],
    "frame": ["outer_frame", "inner_opening", "corner_fillets"],
    "holder": ["retaining_walls", "stable_base", "access_clearance"],
    "cookie_cutter": ["continuous_cutting_wall", "handle_rim", "bridged_islands"],
    "mug_base": ["stable_footprint", "contact_surface", "rounded_edges"],
    "display_stand": ["stable_base", "support_column", "display_surface"],
    "parametric_text": ["text_solid", "base_plate", "merged_letters"],
    "mechanical_part": ["solid_body", "fillets", "chamfers"],
}

RISKS = {
    "phone_stand": ["Check tipping stability."],
    "box": ["Check wall thickness and corner strength."],
    "organizer": ["Check compartment wall thickness."],
    "keychain": ["Check ring hole reinforcement and text readability."],
    "name_plate": ["Check text stroke width and extrusion depth."],
    "coin": ["Check relief depth and rim thickness."],
    "medal": ["Check hanger loop strength and relief clarity."],
    "frame": ["Check corner strength and opening dimensions."],
    "holder": ["Check object fit clearance and retained item access."],
    "cookie_cutter": ["Check continuous cutting wall and no isolated islands."],
    "mug_base": ["Check footprint stability and mug contact area."],
    "display_stand": ["Check base stability and display surface angle."],
    "parametric_text": ["Check merged letters and readable stroke width."],
    "mechanical_part": ["Check for zero-thickness features."],
}


def build_engineering_spec(intent: CadIntent) -> EngineeringSpec:
    dimensions = dict(intent.dimensions_mm)
    wall_thickness = _dimension(dimensions, "wall_thickness", 2.4)
    fillet = _dimension(dimensions, "fillet", 2.0)
    chamfer = _dimension(dimensions, "chamfer", 0.5)

    return EngineeringSpec(
        object_type=intent.object_type,
        object_subtype=intent.object_subtype,
        material=intent.material,
        printer_process=intent.printer_process,
        units="mm",
        dimensions_mm=dimensions,
        functional_requirements=_functional_requirements(intent),
        constraints=[
            "Generate from this Engineering Specification, not from the raw prompt.",
            "Design support-free when feasible.",
        ],
        manufacturing_notes=[
            "Use PLA/FDM-safe wall thickness.",
            "Round load-bearing edges.",
            "Avoid zero-thickness geometry.",
        ],
        cad_features=FEATURES.get(intent.object_subtype, FEATURES["mechanical_part"]),
        risk_flags=RISKS.get(intent.object_subtype, RISKS["mechanical_part"]),
        assumptions=intent.assumptions,
        wall_thickness_mm=wall_thickness,
        minimum_feature_size_mm=0.6,
        fillet_mm=fillet,
        chamfer_mm=chamfer,
        support_free=intent.support_free,
        export_formats=["STEP", "STL"],
        validation_threshold=80,
    )


def _functional_requirements(intent: CadIntent) -> list[str]:
    requirements = [
        f"Create a parametric {intent.object_type}.",
        "Export STEP and STL.",
    ]
    if intent.object_subtype == "phone_stand":
        requirements.extend([
            "Hold a phone at a stable viewing angle.",
            "Include a front lip.",
            "Use a broad stable base.",
        ])
    if intent.text_value:
        requirements.append(f"Include text value: {intent.text_value}.")
    return requirements


def _dimension(
    dimensions: dict[str, float | str],
    key: str,
    default: float,
) -> float:
    value = dimensions.get(key)
    return value if isinstance(value, float) else default
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_cad_spec.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/cad/spec.py tests/backend/test_cad_spec.py
git commit -m "feat: build subtype cad specs"
```

---

### Task 5: CAD Prompt Composer

**Files:**
- Create: `src/agents/cad/composer.py`
- Create: `tests/backend/test_cad_composer.py`

**Interfaces:**
- Produces: `render_engineering_spec_markdown(spec: EngineeringSpec) -> str`.
- Produces: `render_cadquery_prompt(spec: EngineeringSpec, primary_skill: str, supporting_skills: list[str], knowledge_rules: list[str]) -> str`.

- [ ] **Step 1: Write failing composer tests**

Create `tests/backend/test_cad_composer.py`:

```python
from src.agents.cad.composer import render_cadquery_prompt, render_engineering_spec_markdown
from src.shared.models import EngineeringSpec


def _spec() -> EngineeringSpec:
    return EngineeringSpec(
        object_type="Phone Stand",
        object_subtype="phone_stand",
        dimensions_mm={"height": 120.0},
        constraints=["Design support-free when feasible."],
        manufacturing_notes=["Use PLA/FDM-safe wall thickness."],
        cad_features=["rear_support", "front_lip"],
        risk_flags=["Check tipping stability."],
        assumptions=["Viewing angle not specified; assume 65 degrees."],
    )


def test_renders_engineering_spec_markdown() -> None:
    markdown = render_engineering_spec_markdown(_spec())

    assert "# Engineering Specification" in markdown
    assert "Object subtype: phone_stand" in markdown
    assert "Viewing angle not specified" in markdown


def test_cadquery_prompt_uses_spec_as_source_of_truth() -> None:
    prompt = render_cadquery_prompt(
        _spec(),
        "cadquery/generate_phone_stand.md",
        ["cadquery/fillet_optimizer.md"],
        ["Include a stable back support and front retaining lip."],
    )

    assert "Read `artifacts/engineering_spec.json` first" in prompt
    assert "Do not generate CadQuery directly from `prompt.md`" in prompt
    assert "cadquery/generate_phone_stand.md" in prompt
    assert "height: 120.0" in prompt
    assert "Design support-free when feasible." in prompt
    assert "Use PLA/FDM-safe wall thickness." in prompt
    assert "Viewing angle not specified" in prompt
    assert "Check tipping stability." in prompt
    assert "Validation threshold: 80" in prompt
    assert "rear_support" in prompt
    assert "Export both STEP and STL" in prompt
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_cad_composer.py -v
```

Expected: fail because `src.agents.cad.composer` does not exist.

- [ ] **Step 3: Implement composer**

Create `src/agents/cad/composer.py`:

```python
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
        f"Supporting skills: {', '.join(f'`{skill}`' for skill in supporting_skills) or '_None_'}",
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
    lines.extend([
        "",
        "## Constraints",
    ])
    lines.extend(f"- {constraint}" for constraint in spec.constraints)
    lines.extend(["", "## Manufacturing Notes"])
    lines.extend(f"- {note}" for note in spec.manufacturing_notes)
    lines.extend(["", "## Assumptions"])
    lines.extend(f"- {assumption}" for assumption in spec.assumptions or ["None"])
    lines.extend(["", "## Risk Flags"])
    lines.extend(f"- {risk}" for risk in spec.risk_flags)
    lines.extend([
        "",
        "## Required CAD Features",
    ])
    lines.extend(f"- {feature}" for feature in spec.cad_features)
    lines.extend(["", "## Printability Checklist"])
    lines.extend([
        "- Keep geometry watertight and manifold.",
        "- Respect minimum wall thickness and feature size.",
        "- Round sharp load-bearing edges.",
        "- Design support-free when feasible.",
    ])
    lines.extend(["", "## Knowledge Rules"])
    lines.extend(f"- {rule}" for rule in knowledge_rules)
    lines.extend(["", "## Export Requirements"])
    lines.extend([
        "- Export both STEP and STL.",
        "- Save final deliverables only in `output/`.",
        "- Save generated Python and logs in `artifacts/`.",
    ])
    lines.extend(["", "## Quality Loop"])
    lines.extend([
        "- Validate geometry, topology, printability, visual quality, and output completeness.",
        "- If score is below threshold, improve the Engineering Specification and retry.",
        "- Stop after 3 total iterations.",
    ])
    return "\n".join(lines) + "\n"
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_cad_composer.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/cad/composer.py tests/backend/test_cad_composer.py
git commit -m "feat: render cad artifacts"
```

---

### Task 6: CAD Knowledge Packs And Skill Docs

**Files:**
- Add/modify: `knowledge/cad_rules/*.json`
- Add/modify: `skills/cadquery/*.md`
- Create: `tests/backend/test_cad_assets.py`

**Interfaces:**
- CAD knowledge packs must exist for every supported subtype.
- CAD primary skill docs must exist for every supported subtype.
- Optimizer skill docs must exist for fillet/chamfer support.
- Each CAD knowledge pack must expose rules for assumptions, CAD features, printability hazards, and validation notes through structured JSON keys while staying compatible with the shared knowledge loader.

- [ ] **Step 1: Write failing asset tests**

Create `tests/backend/test_cad_assets.py`:

```python
import json
from pathlib import Path

from src.agents.cad.skills import PRIMARY_SKILLS


def test_primary_skill_docs_exist() -> None:
    root = Path("skills")

    for skill in PRIMARY_SKILLS.values():
        assert (root / skill).exists(), f"Missing skill doc: {skill}"


def test_optimizer_skill_docs_exist() -> None:
    assert Path("skills/cadquery/fillet_optimizer.md").exists()
    assert Path("skills/cadquery/chamfer_optimizer.md").exists()


def test_cad_knowledge_pack_exists_for_each_subtype() -> None:
    cad_rule_dir = Path("knowledge/cad_rules")
    tags: set[str] = set()

    for path in cad_rule_dir.glob("*.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        tags.update(payload["tags"])

    for subtype in PRIMARY_SKILLS:
        assert subtype in tags, f"Missing cad_rules knowledge tag: {subtype}"


def test_cad_knowledge_packs_include_mvp_rule_sections() -> None:
    required_keys = {
        "default_assumptions",
        "cad_features",
        "printability_hazards",
        "validation_notes",
    }

    for path in Path("knowledge/cad_rules").glob("*.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if "cad" not in payload.get("tags", []):
            continue
        missing = required_keys.difference(payload)
        assert not missing, f"{path} missing keys: {sorted(missing)}"
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_cad_assets.py -v
```

Expected: fail for missing skill docs or missing knowledge-pack MVP sections.

- [ ] **Step 3: Add missing skill docs**

For each missing file under `skills/cadquery/`, add a concise markdown skill doc with:

```markdown
# <Skill Name>

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Purpose

Generate a CadQuery model from `artifacts/engineering_spec.json` for this object family.

## Required Inputs

- `artifacts/engineering_spec.json`
- `artifacts/cadquery_prompt.md`

## Rules

- Do not generate CadQuery directly from `prompt.md`.
- Use named dimensions from the Engineering Specification.
- Export both `output/model.step` and `output/model.stl`.
- Keep geometry watertight and manifold.
- Apply printability rules from the Engineering Specification.
```

- [ ] **Step 4: Add or enrich CAD knowledge packs**

For each subtype missing from `knowledge/cad_rules/`, add a JSON pack. For existing packs, add these keys while preserving existing `id`, `name`, `category`, `tags`, `description`, `rules`, and `examples`:

```json
{
  "default_assumptions": [
    "Use conservative printable dimensions when not specified."
  ],
  "cad_features": [
    "stable_base",
    "rounded_edges"
  ],
  "printability_hazards": [
    "Thin walls may fail on FDM printers."
  ],
  "validation_notes": [
    "Check watertightness, wall thickness, and feature size."
  ]
}
```

- [ ] **Step 5: Run asset tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_cad_assets.py -v
```

Expected: pass.

- [ ] **Step 6: Commit**

```powershell
git add knowledge/cad_rules skills/cadquery tests/backend/test_cad_assets.py
git commit -m "feat: add cad knowledge and skill docs"
```

---

### Task 7: Wire CAD Pipeline To New Modules

**Files:**
- Modify: `src/agents/cad/pipeline.py`
- Modify: `tests/backend/test_cad_pipeline.py`

**Interfaces:**
- Consumes: `analyze_cad_intent`, `build_engineering_spec`, `select_cad_skills`, composer functions.
- Produces richer `PipelinePlan` metadata and artifacts.

- [ ] **Step 1: Add failing pipeline assertions**

Append to `tests/backend/test_cad_pipeline.py` and ensure `json` is imported:

```python
def test_cad_pipeline_selects_subtype_specific_skill() -> None:
    request = PipelineRequest(
        prompt="Name plate that says Maya, 120 mm wide",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD product keyword: name plate",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    spec_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/engineering_spec.json"
    )
    spec = json.loads(spec_artifact.content)

    assert plan.selected_skill == "cadquery/generate_name_plate.md"
    assert plan.selected_subtype == "name_plate"
    assert isinstance(plan.supporting_skills, list)
    assert spec["object_subtype"] == "name_plate"
    assert any("name_plate" in reference for reference in plan.knowledge_references)
    assert "cadquery/generate_name_plate.md" in plan.to_job_metadata()["selected_skill"]
    assert plan.to_job_metadata()["selected_subtype"] == "name_plate"
    assert plan.to_job_metadata()["supporting_skills"] == plan.supporting_skills


def test_cadquery_prompt_references_engineering_spec_not_raw_prompt() -> None:
    request = PipelineRequest(
        prompt="Pencil holder",
        requested_engine="auto",
        quality="balanced",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.75,
        reason="matched generic holder keyword",
        selected_engine="cadquery",
        selected_skill="cadquery/generate_stl.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())
    prompt_artifact = next(
        artifact for artifact in plan.intermediate_artifacts
        if artifact.path == "artifacts/cadquery_prompt.md"
    )

    assert "Read `artifacts/engineering_spec.json` first" in prompt_artifact.content
    assert "Do not generate CadQuery directly from `prompt.md`" in prompt_artifact.content
    assert "Pencil holder" not in prompt_artifact.content


def test_missing_requested_skill_falls_back_to_subtype_skill() -> None:
    request = PipelineRequest(
        prompt="Phone stand 120 mm height",
        requested_engine="auto",
        quality="balanced",
        selected_skill="cadquery/missing_manual_skill.md",
    )
    decision = RouteDecision(
        pipeline="parametric_cad",
        confidence=0.95,
        reason="matched CAD product keyword: phone stand",
        selected_engine="cadquery",
        selected_skill="cadquery/missing_manual_skill.md",
    )

    plan = compose_plan(request, decision, load_default_knowledge())

    assert plan.selected_skill == "cadquery/generate_phone_stand.md"
    assert any("Missing requested skill doc" in warning for warning in plan.warnings)
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_cad_pipeline.py -v
```

Expected: fail because `pipeline.py` still uses its internal simple builder.

- [ ] **Step 3: Refactor `pipeline.py`**

Replace CAD pipeline internals so `compose_plan()`:

```python
from backend.app.core.config import BASE_DIR
from src.agents.cad.composer import render_cadquery_prompt, render_engineering_spec_markdown
from src.agents.cad.intent import analyze_cad_intent
from src.agents.cad.skills import select_cad_skills
from src.agents.cad.spec import build_engineering_spec

intent = analyze_cad_intent(request.prompt, request.additional_instructions)
spec = build_engineering_spec(intent)
skills = select_cad_skills(intent.object_subtype, spec.dimensions_mm, BASE_DIR)
packs = knowledge.match_tags(
    {
        intent.object_subtype,
        "cad",
        "engineering",
        "fdm",
        spec.material.lower(),
    }
)
rules = [rule for pack in packs for rule in pack.rules]
manual_skill_warnings: list[str] = []
selected_skill = skills.primary_skill
if request.selected_skill:
    requested_skill_path = BASE_DIR / "skills" / request.selected_skill
    if requested_skill_path.exists():
        selected_skill = request.selected_skill
    else:
        manual_skill_warnings.append(
            f"Missing requested skill doc: {request.selected_skill}; "
            f"using {skills.primary_skill}."
        )
```

Artifacts:

```python
IntermediateArtifact(
    path="artifacts/engineering_spec.json",
    kind="engineering_spec",
    format="json",
    role="execution_source",
    content=spec.model_dump_json(indent=2),
)
IntermediateArtifact(
    path="artifacts/engineering_spec.md",
    kind="engineering_spec",
    format="markdown",
    role="execution_source",
    content=render_engineering_spec_markdown(spec),
)
IntermediateArtifact(
    path="artifacts/cadquery_prompt.md",
    kind="cadquery_prompt",
    format="markdown",
    role="execution_source",
    content=render_cadquery_prompt(spec, selected_skill, skills.supporting_skills, rules),
)
```

The returned `PipelinePlan` must set:

```python
selected_skill=selected_skill,
selected_subtype=intent.object_subtype,
supporting_skills=skills.supporting_skills,
knowledge_references=[pack.id for pack in packs],
warnings=knowledge.warnings + skills.warnings + manual_skill_warnings,
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_cad_pipeline.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/cad/pipeline.py tests/backend/test_cad_pipeline.py
git commit -m "feat: wire cad pipeline modules"
```

---

### Task 8: Workspace Regression And Final Verification

**Files:**
- Modify: `tests/backend/test_workspace.py`

**Interfaces:**
- Workspace job creation must write subtype-aware CAD artifacts.

- [ ] **Step 1: Add workspace regression assertions**

Append to `tests/backend/test_workspace.py`:

```python
def test_cad_job_workspace_uses_subtype_specific_skill(tmp_jobs_root: Path) -> None:
    with patch("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root):
        mgr = WorkspaceManager()
        job = mgr.create_job(
            _make_payload(
                prompt="Name plate that says Maya, 120 mm wide",
                engine_mode="auto",
            )
        )

    job_dir = Path(job.job_folder)
    spec = json.loads(
        (job_dir / "artifacts" / "engineering_spec.json").read_text(encoding="utf-8")
    )
    cadquery_prompt = (
        job_dir / "artifacts" / "cadquery_prompt.md"
    ).read_text(encoding="utf-8")

    assert job.selected_skill == "cadquery/generate_name_plate.md"
    assert job.pipeline_plan["selected_subtype"] == "name_plate"
    assert isinstance(job.pipeline_plan["supporting_skills"], list)
    assert spec["object_subtype"] == "name_plate"
    assert any("name_plate" in reference for reference in job.pipeline_plan["knowledge_references"])
    assert "cadquery/generate_name_plate.md" in job.workspace_md
    assert "Read `artifacts/engineering_spec.json` first" in cadquery_prompt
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
git commit -m "test: cover subtype cad job artifacts"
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
git push -u origin agent/parametric-cad-pipeline
```

- [ ] Open a draft PR titled `Add parametric CAD pipeline MVP`.

## Plan Review Notes

Spec coverage:

- CAD subtype classification is covered by Task 2.
- Engineering Specification expansion is covered by Tasks 1 and 4.
- Skill mapping is covered by Task 3.
- Prompt composition is covered by Task 5.
- CAD knowledge and skill docs are covered by Task 6.
- Job artifact regression is covered by Tasks 7 and 8.
- Local CadQuery execution is intentionally excluded.
