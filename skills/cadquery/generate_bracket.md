# generate_bracket.md — CadQuery Bracket Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate structurally optimized mechanical mounting brackets (L-brackets, flat plates, wall mounts) with precise screw clearances and reinforcing gussets using CadQuery.

---

## Required Inputs
- **Bracket Type**: E.g. flat, L-bracket (right-angle), offset.
- **Dimensions**: Length, width, thickness (mm).
- **Hole layout**: Screw diameters, countersinks, coordinate locations.
- **Reinforcement**: Gusset width and quantity (if L-bracket).

---

## Engineering Rules
1. **Thickness and Load Bearing**:
   - Medium-load structural brackets must be at least 5.0mm - 8.0mm thick in 3D prints.
   - High stress-concentration points (right-angle bends) require reinforcing gussets (triangular ribs) or substantial fillets (radius >= thickness).
2. **Bolt Clearance**:
   - Mounting holes must support standard metric fasteners (e.g. M3, M4, M5, M8).
   - Clearances: Standard hole size = thread size + 0.3mm to 0.5mm (for printed hole shrinkage).
   - Countersinks/Counterbores: Ensure recess depth matches fastener head specifications exactly.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Mounting hole spacing tolerance: ±0.1mm.

---

## Printing Rules
- **Orientation**: Orient flat on the side face or the widest surface to maximize print bed adhesion and ensure optimal layer strength (avoid printing right-angle brackets with layers running perpendicular to tension).
- **Infill**: Minimum 40% gyroid infill for mechanical parts.

---

## CadQuery Coding Rules
- Use Workplanes and local coordinates. Chain `.rect()`, `.vertices()`, and `.hole()` to locate holes relative to center coordinates or boundaries.
- Avoid hardcoded values; define dimensions as parameters.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use balanced quality tolerance settings for stl export (`tolerance=0.1`).

---

## Validation Rules
- Verify the bracket does not contain floating or disconnected parts.
- Confirm countersinks are correctly oriented.

---

## Repair Strategy
- **Issue**: Selector failed (e.g. `.edges("|Y")` or `.faces(">Z")`).
  - **Resolution**: Use clear coordinate selectors. When building complex geometries, do not rely on indices; select by bounding boxes or face orientation vectors.

---

## Examples

### Heavy-Duty L-Bracket with Gusset & Countersunk Holes
```python
import os
import cadquery as cq

# Dimensions
width = 40.0
height = 60.0
length = 60.0
thickness = 6.0
hole_dia = 5.3        # Clear M5 screw
screw_margin = 15.0
gusset_thick = 5.0

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Base L-shape by extruding a 2D profile
profile = (
    cq.Sketch()
    .segment((0, 0), (length, 0))
    .segment((length, thickness))
    .segment((thickness, thickness))
    .segment((thickness, height))
    .segment((0, height))
    .close()
    .assemble()
)
bracket = cq.Workplane("ZY").placeSketch(profile).extrude(width)

# 2. Add mounting holes on the bottom flange
bracket = (
    bracket
    .faces("<Z")
    .workplane()
    .center(length/2.0 + thickness/2.0, 0)
    .rect(length - thickness - 2 * screw_margin, width - 2 * screw_margin)
    .vertices()
    .hole(hole_dia)
)

# 3. Add mounting holes on the back flange
bracket = (
    bracket
    .faces("<X")
    .workplane()
    .center(height/2.0 + thickness/2.0, 0)
    .rect(height - thickness - 2 * screw_margin, width - 2 * screw_margin)
    .vertices()
    .hole(hole_dia)
)

# 4. Add reinforcing gusset in the center
gusset = (
    cq.Workplane("XY")
    .center(thickness, width/2.0 - gusset_thick/2.0)
    .workplane(offset=0)
    .polyline([(0, 0), (length - thickness - 2.0, 0), (0, height - thickness - 2.0)])
    .close()
    .extrude(gusset_thick)
)

# 5. Union gusset and fillet the inside corner
final_bracket = bracket.union(gusset).edges("|Y and >X").fillet(3.0)

# Export
cq.exporters.export(final_bracket, os.path.join(output_dir, 'model.step'))
cq.exporters.export(final_bracket, os.path.join(output_dir, 'model.stl'), tolerance=0.1)
```

---

## Common Failure Cases
- **Wrong Layer orientation**: L-brackets printed sitting upright fail along the layer lines when loaded. Ensure printing rules highlight side-lying orientation.
- **Hole alignment issues**: Using center positions without accounting for the thickness of the bracket wall. Always offset origin by wall thickness when working with right angles.
