# Parametric CAD Pipeline MVP Design

## Status

Approved design for milestone 2 of the AI-powered STL generation platform.

## Context

Milestone 1 added the core plugin pipeline layer. Jobs created through the existing FastAPI backend now receive a `pipeline_plan`, shared JSON knowledge references, quality-loop metadata, and intermediate artifacts. CAD jobs currently write:

- `artifacts/engineering_spec.json`
- `artifacts/engineering_spec.md`
- `artifacts/cadquery_prompt.md`

The current CAD plugin is intentionally conservative. It can identify basic CAD requests and produce a simple Engineering Specification, but it does not yet deeply classify object subtypes, choose object-specific CAD skills, capture assumptions, or produce strong object-specific CadQuery instructions.

Milestone 2 deepens only the Parametric CAD pipeline. It does not add local CadQuery runtime execution.

## Goals

- Improve CAD intent analysis for common printable product and mechanical categories.
- Always create a richer intermediate Engineering Specification before CadQuery instructions.
- Select the best CadQuery skill document for the detected object subtype.
- Add CAD knowledge packs for the requested object families.
- Add object-specific assumptions, feature rules, hazards, and validation guidance.
- Strengthen `artifacts/cadquery_prompt.md` so it is a reliable execution source.
- Keep the system plugin-based, local-first, JSON-backed, and simple.

## Non-Goals

- Do not run CadQuery locally in this milestone.
- Do not generate final STL, STEP, or Python files inside the backend.
- Do not add background workers, queues, databases, or cloud services.
- Do not change the frontend workflow unless required by backend compatibility.
- Do not replace the existing `WorkspaceManager` job-folder architecture.

## Architecture

Split the current CAD plugin into focused modules under `src/agents/cad/`:

```text
src/agents/cad/
  __init__.py
  manifest.json
  intent.py
  spec.py
  skills.py
  composer.py
  pipeline.py
```

Responsibilities:

- `intent.py`: classify CAD object subtype and extract prompt signals.
- `spec.py`: convert intent plus request data into an Engineering Specification.
- `skills.py`: map object subtypes to CadQuery skill documents.
- `composer.py`: render strict markdown artifacts from the Engineering Specification.
- `pipeline.py`: remain the plugin entry point and orchestrate the modules.

The backend integration stays in `backend/app/services/workspace.py`. It continues to call `compose_pipeline_plan()` and write the returned intermediate artifacts.

## CAD Object Subtypes

Milestone 2 supports these subtypes:

- `phone_stand`
- `box`
- `organizer`
- `keychain`
- `name_plate`
- `coin`
- `medal`
- `frame`
- `holder`
- `cookie_cutter`
- `mug_base`
- `display_stand`
- `parametric_text`
- `mechanical_part`

The classifier uses deterministic local rules. If multiple subtypes match, it chooses the most specific product subtype before generic `holder` or `mechanical_part`. For example, "phone holder stand" should classify as `phone_stand`, not generic `holder`.

`holder` is a first-class subtype for generic holders that are not better described as phone stands, display stands, mug bases, frames, or mechanical fixtures. Because it is broad by nature, `holder` returns `confidence: generic`, while more specific subtypes such as `phone_stand` or `cookie_cutter` return `confidence: specific`.

## Engineering Specification

Extend the existing `EngineeringSpec` model with:

- `object_subtype`
- `units`
- `constraints`
- `manufacturing_notes`
- `cad_features`
- `risk_flags`
- `assumptions`

Existing fields remain:

- `object_type`
- `material`
- `printer_process`
- `dimensions_mm`
- `functional_requirements`
- `wall_thickness_mm`
- `minimum_feature_size_mm`
- `fillet_mm`
- `chamfer_mm`
- `support_free`
- `export_formats`
- `validation_threshold`

The specification must distinguish extracted values from assumptions. If a prompt omits dimensions, the spec uses conservative defaults and records them in `assumptions`.

Example:

```json
{
  "object_type": "Phone Stand",
  "object_subtype": "phone_stand",
  "material": "PLA",
  "printer_process": "FDM",
  "units": "mm",
  "dimensions_mm": {
    "height": 120.0,
    "viewing_angle_degrees": 65.0,
    "thickness": 5.0,
    "fillet": 2.0
  },
  "functional_requirements": [
    "Hold a phone at a stable viewing angle.",
    "Include a front lip.",
    "Use a broad stable base."
  ],
  "constraints": [
    "Generate from this Engineering Specification, not from the raw prompt.",
    "Design support-free when feasible."
  ],
  "manufacturing_notes": [
    "Use PLA/FDM-safe wall thickness.",
    "Round load-bearing edges."
  ],
  "cad_features": [
    "rear_support",
    "front_lip",
    "fillets"
  ],
  "risk_flags": [
    "Check tipping stability."
  ],
  "assumptions": [],
  "wall_thickness_mm": 5.0,
  "minimum_feature_size_mm": 0.6,
  "fillet_mm": 2.0,
  "chamfer_mm": 0.5,
  "support_free": true,
  "export_formats": ["STEP", "STL"],
  "validation_threshold": 80
}
```

## Dimension And Constraint Extraction

The parser should extract common numeric values from prompt and additional instructions:

- Heights, widths, depths, lengths, diameters, radii, thicknesses.
- Viewing angle in degrees.
- Fillet and chamfer sizes.
- Wall thickness.
- Text values for name plates, keychains, medals, and parametric text.
- Material names, initially PLA as the default.
- Printer/process names, initially FDM as the default.
- Support-free/support free flags.

Parsing remains deterministic and local. It should be conservative: only extract values when the surrounding words make the meaning clear.

## Skill Mapping

Add or align these CadQuery skill documents under `skills/cadquery/`:

- `generate_phone_stand.md`
- `generate_box.md`
- `generate_organizer.md`
- `generate_keychain.md`
- `generate_name_plate.md`
- `generate_coin.md`
- `generate_medal.md`
- `generate_frame.md`
- `generate_holder.md`
- `generate_cookie_cutter.md`
- `generate_mug_base.md`
- `generate_display_stand.md`
- `generate_parametric_text.md`
- `generate_parametric_part.md`
- `fillet_optimizer.md`
- `chamfer_optimizer.md`

`src/agents/cad/skills.py` maps each subtype to one primary generation skill. Fillet and chamfer optimizers are supporting skills referenced in the prompt when relevant, not primary job skills.

## CAD Knowledge Packs

Add JSON knowledge packs for all supported subtypes under `knowledge/cad_rules/`.

Each pack should include:

- Subtype tags.
- Functional rules.
- Default assumptions.
- Required CAD features.
- Printability hazards.
- Validation notes.

The shared knowledge engine remains unchanged unless richer filtering is required. Any new knowledge format must stay backward compatible with existing packs.

## CadQuery Prompt Composer

`artifacts/cadquery_prompt.md` must include:

- Source-of-truth warning.
- Selected object subtype and primary skill.
- Full named Engineering Specification summary.
- Required CadQuery modeling strategy.
- Object-specific feature checklist.
- Printability checklist.
- Export requirements: STEP and STL.
- Quality-loop retry instruction.
- Prohibition on raw prompt generation.

The prompt should instruct the AI executor to read `artifacts/engineering_spec.json` first and generate CadQuery from that specification only.

## Object-Specific Validation Notes

Each subtype gets targeted risk checks:

- Phone stands: tipping stability, front lip height, back angle, support-free geometry.
- Boxes and organizers: wall thickness, internal compartments, filleted corners.
- Keychains: reinforced ring hole, text readability, minimum stroke width.
- Name plates and parametric text: text extrusion depth, readable strokes, merged letters.
- Coins and medals: relief depth, rim thickness, emboss/deboss clarity.
- Frames: corner strength, opening dimensions, wall continuity.
- Holders: object fit clearance, wall thickness, base stability, and retained item access.
- Cookie cutters: continuous cutting wall, handle rim, no isolated islands.
- Mug bases and display stands: stable footprint and adequate contact surfaces.
- Mechanical parts: conservative dimensions, fillets/chamfers, no zero-thickness features.

## Job Artifacts

Existing CAD artifacts remain:

- `artifacts/engineering_spec.json`
- `artifacts/engineering_spec.md`
- `artifacts/cadquery_prompt.md`

Their content becomes richer, but file names and roles remain stable.

`job.json["pipeline_plan"]` must include:

- Selected subtype.
- Selected primary skill.
- Supporting skills.
- Knowledge references.
- Validation policy.
- Quality loop.

The raw `prompt.md` remains audit material only.

## Error Handling

- The intent analyzer returns `confidence` as `specific`, `generic`, or `fallback`.
- Use `specific` when a first-class subtype rule matches.
- Use `generic` when only generic holder/mechanical terms match. This includes the first-class `holder` subtype.
- Use `fallback` when no subtype rule matches.
- If confidence is `fallback`, use `mechanical_part` with explicit assumptions.
- If a numeric value is ambiguous, do not extract it; record an assumption.
- If a requested skill file is missing, fall back to `cadquery/generate_parametric_part.md` and record a warning.
- If knowledge packs are missing, use built-in subtype defaults and record a warning.

## Testing

Add unit tests for:

- Intent classification for each supported subtype.
- Generic holder prompts, such as "pencil holder", classify as `holder` with `confidence: generic`.
- No-match fallback prompts classify as `mechanical_part` with `confidence: fallback`.
- Dimension extraction for phone stands, boxes, keychains, cookie cutters, and text objects.
- Assumption recording when dimensions are omitted.
- Skill mapping for every subtype.
- Engineering Specification serialization.
- CadQuery prompt content and raw-prompt safeguards.
- Job creation artifacts for representative CAD prompts.

Regression coverage must preserve the existing 42 backend tests from milestone 1.

## Acceptance Criteria

- Auto-routed CAD prompts classify into supported subtypes.
- CAD jobs produce richer Engineering Specifications with subtype, assumptions, features, and risk flags.
- CAD jobs select object-specific primary skills where available.
- New CadQuery skill docs exist for all supported subtypes.
- `artifacts/cadquery_prompt.md` instructs generation from `engineering_spec.json`, never from the raw prompt.
- Existing API behavior remains compatible with the frontend.
- Backend tests, ruff, mypy, and frontend TypeScript checks pass.

## Source References

- CadQuery documentation: https://cadquery.readthedocs.io/
- CadQuery import/export documentation: https://cadquery.readthedocs.io/en/latest/importexport.html
