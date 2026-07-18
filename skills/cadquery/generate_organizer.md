# Organizer

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Purpose

Generate a CadQuery model from `artifacts/engineering_spec.json` for organizers.

## Required Inputs

- `artifacts/engineering_spec.json`
- `artifacts/cadquery_prompt.md`

## Rules

- Do not generate CadQuery directly from `prompt.md`.
- Use named dimensions from the Engineering Specification.
- Model printable compartments and a stable base tray.
- Export both `output/model.step` and `output/model.stl`.
- Keep geometry watertight and manifold.
- Apply printability rules from the Engineering Specification.
