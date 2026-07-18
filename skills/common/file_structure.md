# file_structure.md — Standard File Naming Conventions

> Always read `skills/common/SYSTEM.md` before this file.

---

## Output Files (final deliverables — write to `output/`)

| Filename | Format | When to produce |
|---|---|---|
| `model.stl` | STL (ASCII or binary) | All jobs |
| `model.step` | STEP AP214 | CadQuery jobs only |
| `model.obj` | Wavefront OBJ | Blender jobs with organic/complex topology |
| `preview.png` | PNG render | Optional, if renderer available |

**Rules:**
- Never use spaces in filenames. Use underscores if a descriptive name is needed (`gear_bracket.stl`).
- Use `model.stl` as the primary name unless a more descriptive name is obviously better.
- Never write partial or in-progress files to `output/` — only write when fully complete.

---

## Artifact Files (intermediate — write to `artifacts/`)

| Filename | Description |
|---|---|
| `generated.py` | Primary generated Python script |
| `repair_attempt_1.py` | First repair attempt |
| `repair_attempt_2.py` | Second repair attempt |
| `repair_attempt_3.py` | Third repair attempt |
| `execution.log` | Full stdout + stderr from script execution |
| `validation_report.md` | Geometry validation results |
| `analysis.md` | Prompt analysis and geometry planning notes |

**Rules:**
- Always save `execution.log` — even if execution succeeds.
- Always save `generated.py` — even if it failed.
- Repair attempts must be saved before execution, not after.

---

## Input Files (reference — read-only, inside `input/`)

| Common name | Description |
|---|---|
| `reference.png` | User-uploaded sketch or photo |
| `reference.jpg` | Alternative image format |
| `blueprint.pdf` | Engineering drawing (if provided) |

---

## Filename Best Practices

- All lowercase with underscores: `mounting_plate.stl`, not `MountingPlate.stl`
- No spaces, no special characters, no parentheses
- No version suffixes in `output/` — `model.stl`, not `model_v2_final.stl`
- Repair attempts use sequential numbering: `repair_attempt_1.py`, `repair_attempt_2.py`
