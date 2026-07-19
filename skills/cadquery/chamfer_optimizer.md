# Chamfer Optimizer

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Purpose

Apply printable chamfer strategy from `artifacts/engineering_spec.json`.

## Required Inputs

- `artifacts/engineering_spec.json`
- `artifacts/cadquery_prompt.md`

## Rules

- Use the requested chamfer size when specified.
- Chamfer sharp exposed edges when fillets are not appropriate.
- Keep chamfers printable and smaller than nearby wall thickness.
- Preserve watertight solids.
