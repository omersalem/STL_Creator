# generate_stamp.md — CadQuery Stamp Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate functional custom ink stamps, clay presses, wax seals, and debossing blocks with ergonomic handles and mirrored layout patterns using CadQuery.

---

## Required Inputs
- **Base shape**: Circular, rectangular, or shield profile.
- **Design pattern**: Text, logo, or geometric sketch to emboss.
- **Emboss height**: Depth of stamp relief (typically 1.5mm - 3.0mm).
- **Handle style**: Knob, handle, or slot grip.

---

## Engineering Rules
1. **Mirrored Layout**:
   - **CRITICAL**: The stamp pattern (text, emblem, logo) must be **mirrored (flipped horizontally)** in the code so that the printed impression reads correctly on the stamped surface.
2. **Draft Angles**:
   - Give the embossed features a 5 to 10-degree draft angle (taper) so they release cleanly from ink, wax, or clay without tearing or sticking.
3. **Ergonomic Handle**:
   - Connect a comfortable grip handle. Height: 30mm - 50mm, diameter: 20mm - 30mm.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Relief depth: 1.5mm - 2.5mm (provides clean ink transfer without bottoming out).

---

## Printing Rules
- **Orientation**: Print flat with the stamp face facing UP, or print stamp face and handle separately and join them.
- **Filament**: Suggest flexible TPU for ink stamps (transfers ink much better than hard PLA) or PLA/PETG for wax seals and clay presses.

---

## CadQuery Coding Rules
- Mirror the sketch coordinates before extruding: `.mirror("Y")` or `.scale((-1, 1, 1))`.
- Ensure all text characters are unioned cleanly into the base block.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use high-precision tolerance settings for stl export (`tolerance=0.05`).

---

## Validation Rules
- Verify that the embossed pattern reads backwards when viewing the 3D model.
- Confirm handle and stamp plate are a single merged solid.

---

## Repair Strategy
- **Issue**: Non-manifold edges when unioning text letters to the base plate.
  - **Resolution**: Intersect the letters slightly into the base plate (offset Z origin by 0.5mm into the block) to ensure a robust boolean merge.

---

## Examples

### Custom Round Ink Stamp with Handle (Mirrored Text Outline)
```python
import os
import cadquery as cq

# Dimensions
base_radius = 20.0
base_thick = 5.0
emboss_height = 2.0
handle_height = 35.0
handle_radius = 12.0

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Create the base disk
base = cq.Workplane("XY").cylinder(base_thick, base_radius, centered=(True, True, False))

# 2. Add an ergonomic handle on the bottom (Z=0, extending downwards)
# We use a lofted knob handle shape
handle = (
    cq.Workplane("XY")
    .workplane(offset=0)
    .circle(handle_radius)
    .workplane(offset=-handle_height/2.0)
    .circle(handle_radius - 4.0)
    .workplane(offset=-handle_height/2.0)
    .circle(handle_radius + 2.0)
    .loft(ruled=False)
)

# 3. Create the stamp face text/pattern on top of the base block (Z=base_thick)
# IMPORTANT: Mirror the text horizontally so the stamp reads correctly when pressed
# In CadQuery, we mirror by scaling -1 on the X axis.
stamp_face = (
    cq.Workplane("XY")
    .workplane(offset=base_thick - 0.2) # overlap slightly to avoid non-manifold join
    .text("OK", 12.0, emboss_height + 0.2)
)

# Apply horizontal mirroring
stamp_face = stamp_face.scale((-1, 1, 1))

# Combine all components
stamp = base.union(handle).union(stamp_face)

# Export
cq.exporters.export(stamp, os.path.join(output_dir, 'model.step'))
cq.exporters.export(stamp, os.path.join(output_dir, 'model.stl'), tolerance=0.05)
```

---

## Common Failure Cases
- **Unmirrored text**: Forgetting to flip the layout. Always verify the text reads backwards on the CAD model.
- **Text character islands falling out**: Ensure letters with islands (like O, A, B, P, R, D) are fully merged to the backing plate, otherwise the inner rings fall off.
