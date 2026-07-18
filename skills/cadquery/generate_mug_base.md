# Mug Base

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Purpose

Generate a CadQuery model from `artifacts/engineering_spec.json` for mug bases.

## Required Inputs

- `artifacts/engineering_spec.json`
- `artifacts/cadquery_prompt.md`

## Rules

- Do not generate CadQuery directly from `prompt.md`.
- Use named dimensions from the Engineering Specification.
- Provide a stable footprint and contact surface.
- Export both `output/model.step` and `output/model.stl`.
- Keep geometry watertight and manifold.
- Apply printability rules from the Engineering Specification.
