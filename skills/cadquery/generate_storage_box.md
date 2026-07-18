# generate_storage_box.md — CadQuery Storage Box Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate functional, durable, and clean-printing storage boxes, drawer organizers, and component bins with optional lids and dividers using CadQuery.

---

## Required Inputs
- **Outer dimensions**: Length, width, and height (mm).
- **Wall thickness**: Shell wall width (typically 1.6mm - 3.2mm).
- **Compartments**: Number of rows and columns of dividers.
- **Lip / Stackability**: Features to stack multiple units or hold a lid.

---

## Engineering Rules
1. **Wall Thickness Ratio**:
   - For small boxes (< 100mm): 1.6mm wall thickness (4 perimeters on a 0.4mm nozzle).
   - For medium boxes (100mm - 200mm): 2.4mm wall thickness.
   - For large boxes (> 200mm): 3.2mm wall thickness.
2. **Dividers**:
   - Internal dividers should be slightly thinner than outer walls (e.g. 1.2mm - 1.6mm) and must merge cleanly with the outer shell.
3. **Corner Fillets**:
   - Outer vertical corners should have a fillet of 2.0mm - 5.0mm to improve durability, print speed, and reduce warping.
   - Inner bottom floor corners should have a fillet of 1.0mm - 2.0mm to prevent debris traps and facilitate cleaning.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Lid clearance/tolerance: 0.2mm - 0.4mm gap around the lip to ensure lid fits securely but can be removed easily.

---

## Printing Rules
- **Orientation**: Print flat on the bottom face without supports.
- **Infill**: 15% - 20% grid or gyroid infill for solid bases, solid walls (100% infill) are automatically handled by perimeters.

---

## CadQuery Coding Rules
- Do not use simple nested box subtraction if it creates non-manifold internal surfaces.
- Use `cq.Workplane("XY").box(...)` and then `.shell(thickness, ...)` for the base container, or extrude a 2D sketch with internal offsets.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Set quality tolerances for STL export: `tolerance=0.1`.

---

## Validation Rules
- Verify wall thicknesses are uniform.
- Confirm internal compartments have open top access.

---

## Repair Strategy
- **Issue**: Shell operation fails.
  - **Resolution**: Ensure the face selection for the opening (`.faces(">Z")`) is correct. If the box has external vertical fillets, apply fillets *before* calling `.shell()` to produce uniform wall thickness.

---

## Examples

### 3-Compartment Organizer Bin
```python
import os
import cadquery as cq

# Dimensions
length = 120.0
width = 80.0
height = 40.0
wall_thickness = 2.0
corner_radius = 4.0
divider_count = 2

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Start with base solid
box_base = cq.Workplane("XY").box(length, width, height)

# 2. Fillet vertical edges
box_base = box_base.edges("|Z").fillet(corner_radius)

# 3. Shell to hollow it out from the top face
box_shelled = box_base.faces(">Z").shell(-wall_thickness)

# 4. Add dividers
divider_spacing = length / (divider_count + 1)
for i in range(divider_count):
    x_pos = -length/2.0 + (i + 1) * divider_spacing
    # Create divider shape
    divider = (
        cq.Workplane("XY")
        .workplane(offset=wall_thickness/2.0)
        .box(
            wall_thickness,
            width - 2 * wall_thickness,
            height - wall_thickness,
            centered=(True, True, False)
        )
        .translate((x_pos, 0, 0))
    )
    box_shelled = box_shelled.union(divider)

# Export
cq.exporters.export(box_shelled, os.path.join(output_dir, 'model.step'))
cq.exporters.export(box_shelled, os.path.join(output_dir, 'model.stl'), tolerance=0.1)
```

---

## Common Failure Cases
- **Self-Intersecting Fillets**: If the corner radius exceeds half the box width, geometry generation fails. Keep corner radii small relative to dimensions.
- **Divider misalignment**: Dividers not touching outer walls exactly, leaving tiny gaps. Use `.union()` on slightly overlapping objects to merge them cleanly.
