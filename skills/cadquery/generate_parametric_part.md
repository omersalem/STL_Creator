# generate_parametric_part.md — CadQuery Parametric Part Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate general mechanical parts (such as spacers, motor mounts, couplings, linkages) using strict parametric variables. The code must be cleanly structured so changing variables automatically scales the geometry without error.

---

## Required Inputs
- **Base shape definition**: Rod, disk, profile, or frame.
- **Physical variables**: Heights, outer diameters, inner bore diameters, hole circles.
- **Clearance tolerances**: Values for mating parts.

---

## Engineering Rules
1. **Parametric Consistency**:
   - Every physical dimension must be calculated from a small set of primary inputs (e.g. `inner_diameter`, `wall_thickness`, `outer_diameter = inner_diameter + 2 * wall_thickness`).
2. **Structural Integrity**:
   - Spacers and brackets should have a wall thickness of at least 3.0mm to support structural loads.
   - Use standard fillets to reduce stress concentration at sharp internal corners.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Ensure all dependent equations remain positive (e.g., prevent negative spacing offsets if length is reduced).

---

## Printing Rules
- **Infill**: 30% - 100% depending on mechanical application.
- **Supports**: Avoid designs requiring support structures by applying 45-degree chamfers to overhangs where possible.

---

## CadQuery Coding Rules
- Clearly separate the dimensions section at the top of the file.
- Use simple operations like `.circle()`, `.rect()`, `.extrude()` and `.revolve()`.
- Use relative coordinate math to keep drill targets centered.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use maximum quality tolerance if requested in `job.json`.

---

## Validation Rules
- Verify that changing any primary dimension within ±50% does not break geometry generation.
- Confirm internal bores are through-holes.

---

## Repair Strategy
- **Issue**: Non-manifold geometry during parametric scaling.
  - **Resolution**: Check for divisions by zero or zero-length segments. Use conditional clamping (`max(value, min_limit)`) for sensitive parameters.

---

## Examples

### Parametric Shaft Coupling / Adapter
```python
import os
import cadquery as cq

# Primary Dimensions
d1 = 5.0              # Input shaft diameter (mm)
d2 = 8.0              # Output shaft diameter (mm)
coupling_length = 30.0 # Total coupler length (mm)
wall_thickness = 4.0   # Wall thickness around shafts (mm)
clamp_screw_dia = 3.0  # Diameter for clamp bolts (mm)

# Computed Dimensions
od = max(d1, d2) + 2 * wall_thickness
half_length = coupling_length / 2.0

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Main outer cylinder body
coupler = cq.Workplane("XY").cylinder(coupling_length, od/2.0)

# 2. Cut shaft bores from each side
coupler = coupler.faces(">Z").workplane().hole(d1, depth=half_length)
coupler = coupler.faces("<Z").workplane().hole(d2, depth=half_length)

# 3. Add perpendicular clamp holes
coupler = (
    coupler
    .faces(">X")
    .workplane()
    .center(0, -half_length / 2.0)
    .hole(clamp_screw_dia)
)
coupler = (
    coupler
    .faces(">X")
    .workplane()
    .center(0, half_length / 2.0)
    .hole(clamp_screw_dia)
)

# Export
cq.exporters.export(coupler, os.path.join(output_dir, 'model.step'))
cq.exporters.export(coupler, os.path.join(output_dir, 'model.stl'), tolerance=0.1)
```

---

## Common Failure Cases
- **Overlapping bores**: If coupling length is too short, the two bores overlap and create an invalid internal configuration. Add a check `coupling_length > bore1_depth + bore2_depth`.
- **Hole alignment drift**: Placing holes at hardcoded offsets that do not scale when height or length changes. Calculate offsets relative to the main body's center.
