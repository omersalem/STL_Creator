# Parametric Text

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Purpose

Generate a CadQuery model from `artifacts/engineering_spec.json` for parametric text.

## Required Inputs

- `artifacts/engineering_spec.json`
- `artifacts/cadquery_prompt.md`

## Rules

- Do not generate CadQuery directly from `prompt.md`.
- Use named dimensions from the Engineering Specification.
- Merge letters with each other or a base plate.
- Export both `output/model.step` and `output/model.stl`.
- Keep geometry watertight and manifold.
- Apply printability rules from the Engineering Specification.
