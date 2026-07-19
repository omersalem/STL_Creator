# Mesh Repair

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Mission
Repair generated character meshes before validation and export.

## Rules
- Fill holes.
- Remove duplicate vertices.
- Recalculate normals outside.
- Repair non-manifold edges and isolated vertices.
- Merge loose parts that are intended to print as one model.
- Use voxel remesh when organic intersections cannot be cleaned directly.

## Validation
- Mesh is watertight.
- Mesh is manifold.
- No disconnected accidental islands remain.
