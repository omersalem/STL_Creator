# Printability Checker

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Mission
Validate character meshes against local 3D-printing rules.

## Checks
- Watertight Mesh
- No Non-Manifold geometry
- Minimum wall thickness
- Minimum feature size
- Support-free where possible
- Rounded sharp edges
- Repaired holes
- Merged loose parts
- Stable base contact

## Output
- Validation notes for `artifacts/validation_report.md`.
- A retry recommendation if score is below threshold.
