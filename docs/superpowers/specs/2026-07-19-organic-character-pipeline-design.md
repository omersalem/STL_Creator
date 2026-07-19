# Organic Character Pipeline MVP Design

## Status

Approved design for milestone 3 of the AI-powered STL generation platform.

## Context

Milestone 1 added the shared plugin pipeline layer. Milestone 2 deepened the Parametric CAD pipeline with deterministic intent analysis, Engineering Specifications, subtype-specific skill selection, richer CadQuery prompts, and expanded CAD knowledge packs.

The current Organic Character pipeline already writes:

- `artifacts/enhanced_prompt.json`
- `artifacts/enhanced_prompt.md`

It rewrites prompts before execution and uses shared JSON knowledge packs, but it still keeps most character logic in `src/agents/character/pipeline.py`. It does not yet expose first-class character intent, structured library selection, Hunyuan-specific prompt artifacts, Blender cleanup planning, or role/style/pose/hair/face/clothes metadata.

Milestone 3 deepens only the Organic Character pipeline. It remains artifact-first and does not run Hunyuan3D or Blender locally.

## Goals

- Keep the system plugin-based and avoid a monolithic character pipeline.
- Always rewrite user prompts before Hunyuan3D; never send raw prompts.
- Detect character roles, styles, output use cases, and printability constraints deterministically.
- Select relevant character knowledge libraries for role, style, pose, hair, face, and clothes.
- Produce a Hunyuan-ready prompt artifact from structured prompt intelligence.
- Produce a Blender cleanup plan artifact for downstream mesh repair and STL export.
- Add missing JSON knowledge packs and Blender skill docs needed by the character workflow.
- Preserve existing backend job creation and workspace behavior.

## Non-Goals

- Do not run Hunyuan3D locally in this milestone.
- Do not run Blender or `bpy` locally in this milestone.
- Do not generate STL, OBJ, GLB, or blend files inside the backend.
- Do not add databases, queues, background workers, or cloud services.
- Do not change the frontend workflow unless required by backend compatibility.
- Do not replace the existing `WorkspaceManager` job-folder architecture.

## Architecture

Split the current character plugin into focused modules under `src/agents/character/`:

```text
src/agents/character/
  __init__.py
  manifest.json
  intent.py
  libraries.py
  prompt.py
  composer.py
  pipeline.py
```

Responsibilities:

- `intent.py`: classify character role, style, use case, pose hints, and requested traits.
- `libraries.py`: select matching knowledge packs and Blender skill docs.
- `prompt.py`: build an enhanced prompt model that is safe to send to Hunyuan3D.
- `composer.py`: render markdown artifacts for Hunyuan3D, Blender cleanup, and printability.
- `pipeline.py`: remain the plugin entry point and orchestrate the modules.

The backend integration stays in `backend/app/services/workspace.py`. It continues to call `compose_pipeline_plan()` and write returned intermediate artifacts.

## Character Intent

Milestone 3 supports these first-class roles:

- `graduation`
- `doctor`
- `engineer`
- `teacher`
- `character`

Milestone 3 supports these first-class styles:

- `polymer_clay`
- `chibi`
- `anime`
- `cute`
- `cartoon`

Milestone 3 supports these use cases:

- `miniature`
- `mug_topper`
- `figurine`
- `cake_topper`
- `display_figure`

The classifier uses deterministic local rules. When multiple roles or styles match, it keeps all matched styles and chooses the most specific role. For example, “cute chibi doctor graduation mug topper” should classify as role `doctor`, include `graduation` as a role modifier, include styles `cute` and `chibi`, and set use case `mug_topper`.

If no role matches, use role `character` with an explicit assumption. If no style matches, default to `cute` and `cartoon` as safe printable stylized defaults.

## Enhanced Prompt Model

Extend or replace the current `EnhancedPrompt` usage with a richer character prompt model. The model should remain serializable into `artifacts/enhanced_prompt.json`.

Required fields:

- `intent_summary`
- `rewritten_prompt`
- `hunyuan_prompt`
- `role`
- `role_modifiers`
- `styles`
- `use_case`
- `pose`
- `face_profile`
- `hair_profile`
- `clothing_profile`
- `accessories`
- `applied_libraries`
- `selected_blender_skills`
- `printability_constraints`
- `negative_constraints`
- `assumptions`

The raw user prompt remains audit material only in `prompt.md`. The `rewritten_prompt` and `hunyuan_prompt` must be generated from structured intent and knowledge rules.

## Prompt Intelligence

The prompt engine should follow this deterministic flow:

1. Understand character intent from prompt and additional instructions.
2. Detect role, styles, use case, pose hints, face/hair/clothes/accessory hints.
3. Select matching knowledge packs from the shared knowledge engine.
4. Expand the prompt with role markers, style language, stable pose, and printability constraints.
5. Generate a Hunyuan-ready prompt.
6. Evaluate prompt completeness using simple required-section checks.
7. Improve missing sections once deterministically before writing artifacts.

Prompt rewriting rules:

- Never include “raw prompt” language in the Hunyuan prompt.
- Avoid fragile details: thin fingers, hair strands, glasses, tassels, tools, straps.
- Prefer chunky simplified forms, merged accessories, and stable bases.
- Preserve user-requested identity traits and profession cues when present.
- Add printability-safe defaults when prompt details are omitted.

## Knowledge Packs

Expand JSON packs under:

```text
knowledge/
  characters/
  faces/
  hair/
  clothes/
  poses/
  styles/
  printing_rules/
  repair_rules/
  validators/
```

Existing packs should be enriched while preserving the shared loader fields:

- `id`
- `name`
- `category`
- `tags`
- `description`
- `rules`
- `examples`

Character-related packs should also include structured fields:

- `default_assumptions`
- `prompt_features`
- `printability_hazards`
- `blender_cleanup_notes`
- `validation_notes`

Required role/style coverage:

- Graduation Style
- Doctor Style
- Engineer Style
- Teacher Style
- Polymer Clay Style
- Chibi Style
- Anime Style
- Cute Style
- Cartoon Style
- Pose Library
- Hair Library
- Face Library
- Clothes Library

## Blender Skill Docs

Add or align reusable Blender skill documents under `skills/blender/`:

- `character_builder.md`
- `hair_builder.md`
- `face_builder.md`
- `pose_builder.md`
- `boolean_cleanup.md`
- `mesh_repair.md`
- `retopology.md`
- `auto_decimate.md`
- `printability_checker.md`
- `stl_exporter.md`

Each skill doc should be concise and artifact-driven. It must instruct the downstream executor to read `artifacts/enhanced_prompt.json`, `artifacts/hunyuan_prompt.md`, and `artifacts/blender_cleanup_plan.md` instead of generating from `prompt.md` directly.

## Artifacts

Existing artifacts remain:

- `artifacts/enhanced_prompt.json`
- `artifacts/enhanced_prompt.md`

Add these artifacts:

- `artifacts/hunyuan_prompt.md`
- `artifacts/blender_cleanup_plan.md`
- `artifacts/printability_checklist.md`

Artifact roles:

- `enhanced_prompt.json`: structured source of truth for the character pipeline.
- `enhanced_prompt.md`: readable summary of rewritten prompt intelligence.
- `hunyuan_prompt.md`: prompt intended for Hunyuan3D shape generation.
- `blender_cleanup_plan.md`: downstream Blender cleanup and mesh repair instructions.
- `printability_checklist.md`: validation rules for the generated character mesh.

## Pipeline Plan Metadata

`job.json["pipeline_plan"]` should include:

- selected role or subtype in `selected_subtype`
- selected primary Blender skill in `selected_skill`
- supporting Blender skills in `supporting_skills`
- knowledge references
- validation policy
- quality loop
- warnings

The selected primary skill remains `blender/generate_character.md` unless the user explicitly selects an existing Blender skill. Missing requested skills should fall back to `blender/generate_character.md` and record a warning.

## Printability Rules

Always enforce through prompt and cleanup artifacts:

- Watertight mesh target.
- No non-manifold geometry.
- Minimum wall thickness.
- Minimum feature size.
- Support-free if possible.
- Rounded sharp edges.
- Thickened hair, fingers, glasses, tassels, diplomas, tools, and accessories.
- Merged loose parts.
- Stable pose or integrated base for miniatures and toppers.
- Repair holes and intersecting meshes in Blender cleanup.

## Error Handling

- If no role matches, use `character` and record an assumption.
- If no style matches, default to printable cute/cartoon styling and record an assumption.
- If knowledge packs are missing, use built-in safe defaults and record a warning.
- If a requested Blender skill doc is missing, fall back to `blender/generate_character.md` and record a warning.
- If prompt completeness checks fail, apply one deterministic improvement pass before writing artifacts.
- If the prompt still lacks non-critical fields after improvement, write artifacts with assumptions instead of blocking job creation.

## Testing

Add unit tests for:

- Character intent classification for doctor, engineer, teacher, graduation, generic character.
- Style detection for polymer clay, chibi, anime, cute, and cartoon.
- Use-case detection for mug toppers, miniatures, figurines, cake toppers, and display figures.
- Prompt rewriting never includes the raw user prompt verbatim.
- Hunyuan prompt contains selected role, style, pose, face, hair, clothes, and printability constraints.
- Library selection references relevant knowledge packs and Blender skills.
- Missing requested Blender skill fallback.
- Character knowledge packs include required structured fields.
- Job creation writes all character artifacts and serializes `selected_subtype` plus `supporting_skills`.

Regression coverage must preserve all backend tests from previous milestones.

## Acceptance Criteria

- Organic character jobs produce all five character artifacts.
- `artifacts/hunyuan_prompt.md` is generated from enhanced prompt intelligence, never raw prompt text.
- Character jobs include role/style/use-case metadata and relevant knowledge references.
- Blender cleanup instructions are generated as artifacts but not executed.
- Blender skill docs exist for all required reusable skills.
- Existing CAD behavior remains unchanged.
- Backend tests, ruff, mypy, and frontend TypeScript checks pass.

## Source References

- Hunyuan3D-2: https://github.com/Tencent-Hunyuan/Hunyuan3D-2
- PromptEnhancer: https://github.com/Hunyuan-PromptEnhancer/PromptEnhancer
- Blender Python API: https://docs.blender.org/api/current/
