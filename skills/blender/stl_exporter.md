# STL Exporter

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Mission
Export validated character models to STL.

## Rules
- Apply transforms before export.
- Use millimeters as the working unit.
- Export final files only to `output/`.
- Export `model.stl` after printability validation passes.
- Keep source cleanup artifacts in `artifacts/`.

## Validation
- Exported STL exists in `output/`.
- Exported mesh remains watertight and manifold.
- Scale matches the intended miniature, topper, or figurine use case.
