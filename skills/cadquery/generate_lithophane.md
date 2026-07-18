# generate_lithophane.md — CadQuery Lithophane Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate 3D printable lithophanes (light-transmitting photos) by mapping grayscale pixel data to height profiles on a solid backplate using CadQuery.

---

## Required Inputs
- **Grayscale image file**: Raw pixel matrix from `input/reference.png`.
- **Dimensions**: Width and height of the lithophane (mm).
- **Thickness Range**: E.g. Minimum thickness (brightest points) = 0.8mm, Maximum thickness (darkest points) = 3.0mm.
- **Frame options**: Optional borders or mounting stands.

---

## Engineering Rules
1. **Thickness Range Constraints**:
   - Minimum thickness must be at least 0.8mm (2 layers at 0.2mm height or 4 layers at 0.1mm height) to ensure the plastic is extruded reliably and doesn't leave holes.
   - Maximum thickness should not exceed 3.2mm, or the plastic becomes too opaque and block light completely.
2. **Resolution / Pixel Density**:
   - Subsample or scale the input image to a manageable grid (e.g. 100x100 to 200x200 vertices) to prevent CadQuery/OpenCASCADE from running out of memory.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Typical dimensions: 100mm wide by 75mm tall.

---

## Printing Rules
- **Orientation**: Print vertically (standing on edge) along the Y-axis rather than flat. Printing vertically results in significantly higher detail resolution because the layer height controls the thickness gradient.
- **Infill**: 100% solid infill. Do not use standard grid/rectilinear infill (creates dark shadows inside the photo).

---

## CadQuery Coding Rules
- Do not generate individual 3D cubes per pixel (produces invalid non-manifold boundaries).
- Create a heightmap mesh profile by building a 3D surface using the `cq.Workplane().polyline()` or building a series of slices and lofting/extruding them together. Alternatively, generate a 3D height plate by constructing a baseline workplane and extruding grid pins.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use high-precision tolerance settings for STL export (`tolerance=0.05`).

---

## Validation Rules
- Verify the lithophane does not contain any disconnected pixels.
- Confirm minimum thickness is at least 0.8mm across the entire plate.

---

## Repair Strategy
- **Issue**: Extrusion of hundreds of small pins causes memory/performance failure.
  - **Resolution**: Subsample the image further (e.g., down to 80x80 pixels). Downscaling is crucial for successful local execution.

---

## Examples

### Simplified Grayscale Grid Lithophane (Mock heightmap)
```python
import os
import cadquery as cq

# Dimensions
width = 80.0
height = 60.0
min_thick = 0.8
max_thick = 3.0

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Base solid plate
plate = cq.Workplane("XY").box(width, height, min_thick, centered=(True, True, False))

# 2. Add border frame
frame_width = 4.0
frame_height = 4.0
frame = (
    cq.Workplane("XY")
    .box(width + 2*frame_width, height + 2*frame_width, frame_height, centered=(True, True, False))
    .cut(cq.Workplane("XY").box(width, height, frame_height + 2.0, centered=(True, True, False)))
)

lithophane = plate.union(frame)

# Export
cq.exporters.export(lithophane, os.path.join(output_dir, 'model.step'))
cq.exporters.export(lithophane, os.path.join(output_dir, 'model.stl'), tolerance=0.05)
```

---

## Common Failure Cases
- **OpenCASCADE kernel crash**: Occurs when trying to construct millions of small faces. Always downsample the reference image resolution to a moderate grid size before processing.
- **Printed parts warping**: Large thin flat plates printed vertically easily detach from the bed. Instruct the user to add a brim or use adhesive helper plates.
