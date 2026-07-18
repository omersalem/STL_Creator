# validate_output.md — Blender Output Validation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Purpose

Validate all output files from a completed Blender job before marking it fully done.

---

## Validation Checklist

### 1. Check STL Existence and Size

- `output/model.stl` must exist.
- File size must be greater than 1024 bytes. A smaller file is almost certainly empty.

### 2. Check OBJ (if applicable)

If `expected_outputs` in `job.json` includes `model.obj`:
- `output/model.obj` must exist and be greater than 1024 bytes.
- `output/model.mtl` may accompany it (optional).

### 3. Verify STL Format

Open the first 80 bytes:
- ASCII STL: starts with `solid`, ends with `endsolid`.
- Binary STL: triangle count at byte offset 80 must be greater than 0.

### 4. Check Polygon Count by Quality Level

Read `quality` from `job.json`:

| Quality | Max acceptable polygon count |
|---|---|
| fast | 5,000 |
| balanced | 50,000 |
| accuracy | No limit |

If the STL has far fewer polygons than expected for the quality level, flag as a warning (not a failure).

### 5. Check for Non-Manifold Geometry (optional)

If the Blender script includes a mesh analysis step, check the execution log for non-manifold edge warnings.

### 6. Write Validation Report

Save results to `artifacts/validation_report.md`:

```markdown
# Validation Report

| Check | Result | Details |
|---|---|---|
| model.stl exists | PASS | 128,456 bytes |
| STL format valid | PASS | Binary, 8,204 triangles |
| model.obj exists | PASS | 95,312 bytes |
| Polygon count | PASS | 8,204 (quality: balanced, limit: 50,000) |

**Overall: PASS**
```

If any check fails, update `status.json = failed` and document the reason.
