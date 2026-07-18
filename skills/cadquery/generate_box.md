# generate_box.md — CadQuery Box Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate basic rectangular boxes, enclosures, and structural block shapes with custom width, height, length, and wall thickness configurations using CadQuery.

---

## Required Inputs
- **Dimensions**: Outer Length (X), Width (Y), and Height (Z) in mm.
- **Wall thickness**: Solid shell border thickness.
- **Top face configuration**: E.g. open top, plain solid block, or pocket cut.

---

## Engineering Rules
1. **Wall thickness ratio**:
   - Keep wall thickness consistent throughout the part. Default to 2.0mm.
2. **Strength**:
   - Add structural ribbing if the spans exceed 150mm and wall thickness is less than 3.0mm.
3. **Corner chamfers**:
   - Add a 1.0mm - 2.0mm chamfer or fillet to the bottom edges to reduce the "elephant foot" print effect and prevent warping.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Ensure wall thickness is less than half of the smallest box dimension.

---

## Printing Rules
- **Orientation**: Print flat on the build plate.
- **Infill**: 15% - 20% infill for block structures, solid outlines for thin walls.

---

## CadQuery Coding Rules
- Use `cq.Workplane("XY").box(...)` as the initial base solid.
- To create a simple open box, select the top face `.faces(">Z")` and apply `.shell(-thickness)`.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use balanced quality tolerance settings for stl export (`tolerance=0.1`).

---

## Validation Rules
- Verify the box has a closed floor.
- Ensure outer dimensions match parameters exactly.

---

## Repair Strategy
- **Issue**: Shell fails due to negative thickness offset value or complex vertices.
  - **Resolution**: Use `.shell(-thickness)` to offset inwards. If that fails, build outer and inner box solids separately and subtract the inner box using `.cut()`.

---

## Examples

### Custom Open Utility Box
```python
import os
import cadquery as cq

# Dimensions
length = 100.0
width = 60.0
height = 35.0
wall_thickness = 2.0
base_fillet = 1.5

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Base solid block
box = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))

# 2. Fillet vertical corners and bottom edges
box = box.edges("|Z").fillet(3.0)
box = box.edges("<Z").fillet(base_fillet)

# 3. Hollow out by subtracting a slightly smaller inner box
inner_length = length - 2 * wall_thickness
inner_width = width - 2 * wall_thickness
inner_height = height - wall_thickness

inner_box = (
    cq.Workplane("XY")
    .workplane(offset=wall_thickness)
    .box(inner_length, inner_width, inner_height, centered=(True, True, False))
    .edges("|Z")
    .fillet(3.0 - wall_thickness)
)

final_box = box.cut(inner_box)

# Export
cq.exporters.export(final_box, os.path.join(output_dir, 'model.step'))
cq.exporters.export(final_box, os.path.join(output_dir, 'model.stl'), tolerance=0.1)
```

---

## Common Failure Cases
- **Over-filleting**: Applying a fillet radius that overlaps or is larger than the wall thickness. Ensure vertical corner fillets (`radius`) satisfy `radius > wall_thickness`.
- **Membrane base**: Cutting the inner cavity too deep. Ensure `inner_height = height - wall_thickness` is correct.
