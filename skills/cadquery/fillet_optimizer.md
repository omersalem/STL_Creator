# Fillet Optimizer

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Purpose

Apply printable fillet strategy from `artifacts/engineering_spec.json`.

## Required Inputs

- `artifacts/engineering_spec.json`
- `artifacts/cadquery_prompt.md`

## Rules

- Use the requested fillet size when specified.
- Keep fillets smaller than nearby wall thickness.
- Fillet exposed and load-bearing edges.
- Preserve watertight solids.
