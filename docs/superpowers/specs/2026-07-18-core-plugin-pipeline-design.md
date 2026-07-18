# Core Plugin Pipeline MVP Design

## Status

Approved design for the first milestone of the AI-powered STL generation platform.

## Context

The current project is a local-first FastAPI and React application that prepares self-contained job folders for execution by an AI desktop. It does not run model inference, call AI APIs, or execute generated geometry code itself. Jobs live under `jobs/job_YYYYMMDD_HHMMSS/` and include `workspace.md`, `job.json`, `prompt.md`, `additional.md`, `input/`, `output/`, and `artifacts/`.

This milestone preserves that simple architecture while adding enforceable pipeline intelligence before a job reaches the AI executor.

## Goals

- Route every request to either the Organic Character pipeline or the Parametric CAD pipeline.
- Keep all generation behavior plugin-based.
- Add a shared JSON knowledge engine used by both pipelines.
- Never send raw user prompts as execution prompts.
- For character jobs, generate an enhanced prompt artifact before Hunyuan3D or Blender instructions.
- For CAD jobs, generate an intermediate Engineering Specification before CadQuery instructions.
- Encode the quality loop with a maximum of 3 iterations and a score threshold.
- Keep the system local, simple, modular, and maintainable.

## Non-Goals

- Do not install or run Hunyuan3D in this milestone.
- Do not install or run PromptEnhancer in this milestone.
- Do not add GPU orchestration or model download management.
- Do not replace the existing FastAPI/React job-folder flow.
- Do not add a database.
- Do not build a monolithic generation service.

## Recommended Milestone Order

1. Core Plugin Pipeline MVP.
2. Parametric CAD Pipeline MVP.
3. Organic Character Pipeline MVP.
4. Local Execution Runtime MVP.

## Architecture

Add a new `src/` package that contains the generation-intelligence layer:

```text
src/
  agents/
    character/
    cad/
    shared/
  knowledge/
  prompts/
  skills/
  validators/
  repair/
  blender/
  cadquery/
  stl/
  jobs/
  output/
```

The existing backend remains the API and filesystem shell. On job creation, `backend.app.services.workspace.WorkspaceManager` calls the new pipeline router. The router classifies the prompt and delegates to one plugin. The plugin returns a normalized `PipelinePlan` model.

Core modules:

- `src.shared.models`: Pydantic models for pipeline classification, enhanced prompts, engineering specs, validation policy, retry policy, and selected skills.
- `src.shared.knowledge`: JSON knowledge loader with category and tag lookup.
- `src.shared.router`: deterministic prompt classifier with confidence and route explanation.
- `src.agents.character.pipeline`: organic-character plugin.
- `src.agents.cad.pipeline`: parametric-CAD plugin.
- `src.prompts`: template rendering helpers.
- `src.validators`: validation-policy models and default printability rules.

## Plugin Contract

Each pipeline plugin exposes:

- `manifest.json`: plugin id, label, route type, supported object types, default skill paths, output expectations.
- `compose_plan(request, knowledge) -> PipelinePlan`: converts the user request into safe intermediate artifacts.
- Optional `templates/`: markdown templates for execution prompts.
- Optional `defaults.json`: default materials, print rules, and thresholds.

Plugins must not directly write final STL files. They only produce job artifacts and execution instructions for the current job model.

## Routing

The router classifies prompts as:

- `organic_character`: graduation characters, doctors, engineers, teachers, cartoon, anime, chibi, polymer clay, miniatures, mug toppers, human figures, stylized characters.
- `parametric_cad`: phone stands, boxes, cases, organizers, keychains, cookie cutters, name plates, medals, frames, holders, mechanical parts.

Manual engine choices remain valid, but `auto` uses the router. If a manual engine conflicts with the classifier, the plan records both the requested engine and the selected pipeline so the UI and job folder remain auditable.

## Knowledge Engine

Add shared JSON knowledge packs under:

```text
knowledge/
  characters/
  faces/
  hair/
  clothes/
  poses/
  styles/
  materials/
  cad_rules/
  printing_rules/
  prompt_templates/
  repair_rules/
  validators/
  engineering/
  manufacturing/
```

The loader treats each JSON file as a small knowledge pack with:

- `id`
- `name`
- `category`
- `tags`
- `description`
- `rules`
- optional `examples`

Both pipelines use this same loader. No separate character-only or CAD-only knowledge service is introduced.

## Character Pipeline MVP

The character plugin generates:

- `artifacts/enhanced_prompt.json`
- `artifacts/enhanced_prompt.md`

The enhanced prompt combines:

- Original intent summary.
- Character role and identity.
- Style guidance from style packs.
- Pose guidance from pose packs.
- Hair, face, clothes, and accessory guidance.
- Printability guidance for figurines and mug toppers.
- Negative constraints for fragile features, disconnected parts, holes, and unsupported thin details.

Initial knowledge packs include:

- Polymer clay style.
- Chibi style.
- Anime style.
- Cute style.
- Cartoon style.
- Graduation style.
- Doctor style.
- Engineer style.
- Teacher style.
- Face, hair, clothes, and pose starter packs.

The job workspace instructs the executor to use the enhanced prompt artifact and never send the raw prompt to Hunyuan3D.

## CAD Pipeline MVP

The CAD plugin generates:

- `artifacts/engineering_spec.json`
- `artifacts/engineering_spec.md`
- `artifacts/cadquery_prompt.md`

The Engineering Specification includes:

- Object type.
- Material.
- Printer/process.
- Dimensions in millimeters.
- Functional requirements.
- Wall thickness.
- Minimum feature size.
- Fillet/chamfer policy.
- Support-free target.
- Export formats.
- Validation thresholds.

The CadQuery prompt composer uses the Engineering Specification, CAD rules, manufacturing rules, material rules, and printing rules. The job workspace instructs the executor to generate CadQuery from the spec, never from the raw prompt.

Initial CAD skill categories include:

- Phone Stand.
- Box.
- Organizer.
- Keychain.
- Name Plate.
- Coin.
- Medal.
- Frame.
- Cookie Cutter.
- Mug Base.
- Display Stand.
- Parametric Text.
- Fillet Optimizer.
- Chamfer Optimizer.

## Printability Rules

Every plan includes a validation policy covering:

- Watertight mesh.
- No non-manifold geometry.
- Minimum wall thickness.
- Minimum feature size.
- Support-free if possible.
- Rounded sharp edges.
- Automatic fillets where appropriate.
- Automatic chamfers where appropriate.
- Repair intersecting meshes.
- Repair holes.
- Merge loose parts unless the object is explicitly multi-part.

The existing STL validation suite remains the first implemented validator. New policy data prepares the job for deeper Blender and CadQuery validation in the Parametric CAD Pipeline MVP, Organic Character Pipeline MVP, and Local Execution Runtime MVP milestones.

## Quality Loop

Each job records:

- `max_iterations`: 3.
- `score_threshold`: 80 by default.
- Required evaluation categories: geometry, topology, printability, visual quality, and output completeness.

The workspace instructions require the executor to:

1. Generate from the intermediate artifact.
2. Validate outputs.
3. Improve the enhanced prompt or engineering spec if the score is below threshold.
4. Retry up to 3 iterations.
5. Save validation and iteration artifacts.

## Job Folder Changes

`job.json` gains a `pipeline_plan` object containing:

- `pipeline`
- `route_confidence`
- `route_reason`
- `requested_engine`
- `selected_engine`
- `selected_skill`
- `intermediate_artifacts`
- `knowledge_references`
- `quality_loop`
- `validation_policy`

`workspace.md` gains a Pipeline Plan section that points to the intermediate artifacts and explicitly forbids raw prompt execution.

Existing files remain:

- `prompt.md` stores the raw user request for audit only.
- `additional.md` stores user constraints.
- `output/` remains final deliverables only.
- `artifacts/` stores generated intermediate files and reports.

## External Source Integration

This milestone represents external projects as adapter references and job instructions, not runtime dependencies:

- Hunyuan3D-2: organic 3D shape generation reference and future adapter target.
- PromptEnhancer: prompt-rewriting reference and future adapter target.
- CadQuery: parametric CAD generation target.
- Blender Python API: mesh cleanup, validation, and export target.
- MakeHuman and MB-Lab: character structure references for the Organic Character Pipeline MVP and Local Execution Runtime MVP.

## Error Handling

- If classification confidence is low, default to Parametric CAD only when the prompt names a functional/mechanical object; otherwise default to Organic Character for figure-like prompts.
- If knowledge loading fails, use built-in conservative defaults and record a warning in the plan.
- If an intermediate artifact cannot be written, fail job creation with a clear API error.
- If a selected skill path is missing, fall back to the generic skill for the chosen pipeline and record the fallback.

## Testing

Add focused tests for:

- Prompt classification for character and CAD examples.
- Knowledge pack loading and category lookup.
- Character enhanced prompt generation.
- CAD engineering spec generation.
- Job creation writes the correct intermediate artifacts.
- `workspace.md` references intermediate artifacts.
- Raw prompt is preserved for audit but not presented as the execution source.
- Missing knowledge packs use defaults instead of crashing.

## Acceptance Criteria

- A job created with `auto` routes to exactly one pipeline.
- Character jobs include enhanced prompt artifacts.
- CAD jobs include engineering spec and CadQuery prompt artifacts.
- `job.json` includes `pipeline_plan`.
- `workspace.md` tells the executor to use intermediate artifacts and never raw prompt execution.
- Knowledge packs are JSON files in the requested taxonomy.
- Existing tests still pass.
- New tests cover routing, knowledge loading, artifact writing, and raw-prompt safeguards.
