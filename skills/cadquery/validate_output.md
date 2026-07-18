# validate_output.md — CadQuery Output Validation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Purpose

Validate all output files from a completed CadQuery job before marking it fully done.

---

## Validation Checklist

Run these checks after every successful CadQuery execution:

### 1. Check STL Existence and Size

- `output/model.stl` must exist.
- File size must be greater than 1024 bytes (1 KB). A smaller file is almost certainly empty or corrupt.

### 2. Check STEP Existence and Size

- `output/model.step` must exist.
- File size must be greater than 1024 bytes.

### 3. Verify STL Format

Open the first 80 bytes of `model.stl`:
- If it starts with `solid`, it is ASCII STL. Check that the last line contains `endsolid`.
- If it starts with binary bytes (not `solid`), it is binary STL. The 4-byte integer at offset 80 gives the triangle count. Verify it is greater than 0.

### 4. Verify STEP Format

Open the first line of `model.step`:
- Must start with `ISO-10303-21;`
- Must end with `END-ISO-10303-21;` (near the last line)

### 5. Check for Zero-Volume Geometry

If using CadQuery programmatically:
```python
import cadquery as cq
result = cq.importers.importStep('output/model.step')
bb = result.val().BoundingBox()
volume = (bb.xmax - bb.xmin) * (bb.ymax - bb.ymin) * (bb.zmax - bb.zmin)
assert volume > 0, "Model has zero volume — geometry is degenerate"
```

### 6. Write Validation Report

Save results to `artifacts/validation_report.md`:

```markdown
# Validation Report

| Check | Result | Details |
|---|---|---|
| model.stl exists | PASS | 45,231 bytes |
| model.step exists | PASS | 12,048 bytes |
| STL format valid | PASS | Binary, 1,204 triangles |
| STEP format valid | PASS | ISO-10303-21 |
| Non-zero volume | PASS | 0.00432 mm^3 |

**Overall: PASS**
```

If any check fails, update `status.json = failed` and document the failure reason in the report.
