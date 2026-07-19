# Boolean Cleanup

> Always read `skills/common/SYSTEM.md` before executing this skill.

## Mission
Resolve mesh intersections and loose overlaps before final repair.

## Rules
- Union body, clothes, hair, accessories, and base into printable connected solids.
- Remove hidden internal shells when boolean operations create trapped surfaces.
- Recompute normals after boolean operations.
- Inspect accessories such as diplomas, stethoscopes, tools, books, and glasses.

## Validation
- No intersecting meshes remain.
- No internal floating faces remain.
- The model remains visually consistent with the enhanced prompt.
