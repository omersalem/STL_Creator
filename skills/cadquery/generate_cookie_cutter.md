# generate_cookie_cutter.md — CadQuery Cookie Cutter Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate a food-safe, structurally sound, and clean-cutting 3D printable cookie cutter from an input silhouette, profile, or shape specification using CadQuery.

---

## Required Inputs
- **Outer silhouette or shape geometry**: E.g. star, heart, custom polygon, or SVG path.
- **Size parameters**: Overall width and height (typically 50mm - 100mm).
- **Cutter wall height**: Blade depth (typically 12mm - 18mm).
- **Handle/brim size**: Outer flange width and thickness for structural rigidity and hand comfort.

---

## Engineering Rules
1. **Multi-tiered Wall Design**:
   - **Brim/Handle**: Broad base for pressing down without cutting the hand. Base width: 4mm - 6mm, height: 2mm - 3mm.
   - **Support Wall**: Intermediate transition wall to prevent wall bending. Thickness: 1.5mm - 2.0mm.
   - **Blade/Cutting Edge**: Sharp top edge that tapers down to a clean cut. Thickness: 0.6mm - 0.8mm (exactly 1-2 printer nozzle widths), height: 3mm - 5mm.
2. **Fillets & Safety**:
   - Round the outer handle edges to prevent sharp corners on hands.
   - Taper the cutting blade slightly to ensure smooth dough release.

---

## Dimension Rules
- All dimensions must be in millimeters (mm).
- Maximum cutter height: 20mm.
- Minimum cutting edge thickness: 0.6mm (to allow printing with standard 0.4mm nozzles).
- Tolerances: 0.2mm allowance if multi-piece stamp designs are requested.

---

## Printing Rules
- **Nozzle compatibility**: Optimized for a 0.4mm nozzle with 2-wall loop outline.
- **Orientation**: Print flat on the build plate with the brim/handle facing down.
- **Food safety warning**: Remind users that raw 3D prints are porous; advise using food-safe PETG or coating with epoxy.

---

## CadQuery Coding Rules
- Do not use overlapping solids that cause self-intersections.
- Build the cutter profile as a 2D sketch, offset it outward for the support wall, and further outward for the brim, then extrude each tier.
- Join the extruded bodies using `.union()` or create them as a single clean CAD solid.

---

## Export Rules
- Always export `model.step` and `model.stl` to `output/`.
- Use balanced quality tolerance settings for stl export (`tolerance=0.1`).

---

## Validation Rules
- Verify the model is a manifold, single solid.
- Check that the cutting edge has a consistent thickness of 0.6mm - 0.8mm.

---

## Repair Strategy
- **Issue**: Shell is not closed / Boolean Union fails.
  - **Resolution**: Use 2D sketches and offset operations (`.offset2D()`) to build concentric shapes rather than subtracting complex 3D solids.

---

## Examples

### Concentric Custom Star Cookie Cutter
```python
import os
import cadquery as cq

# Dimensions
size = 75.0            # Overall star span (mm)
blade_height = 15.0    # Cutting depth (mm)
blade_thick = 0.8      # Cutting edge thickness (mm)
support_thick = 1.8    # Support wall thickness (mm)
brim_width = 5.0       # Handle flange width (mm)
brim_height = 2.5      # Handle height (mm)

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# Generate star points (5-point star)
import math
points = []
for i in range(10):
    r = (size / 2.0) if i % 2 == 0 else (size / 4.0)
    angle = i * math.pi / 5.0
    points.append((r * math.cos(angle), r * math.sin(angle)))

# Create wire and build concentric offsets
outer_wire = cq.Workplane("XY").polyline(points).close()

# Extrude Brim/Handle
brim = outer_wire.offset2D(brim_width).extrude(brim_height)

# Extrude Support Wall
support = outer_wire.offset2D(support_thick).extrude(blade_height - 3.0)

# Extrude Cutting Blade
blade = outer_wire.offset2D(blade_thick).extrude(blade_height)

# Combine into a single cookie cutter solid
cookie_cutter = brim.union(support).union(blade)

# Export
cq.exporters.export(cookie_cutter, os.path.join(output_dir, 'model.step'))
cq.exporters.export(cookie_cutter, os.path.join(output_dir, 'model.stl'), tolerance=0.1)
```

---

## Common Failure Cases
- **Overlapping coordinates**: Self-intersection of wire vertices when star/corner angles are too sharp. Use `.offset2D(..., mode="round")` to avoid self-crossing loops.
- **Hollow centers missing**: Ensure the center is completely open and not filled in by wrong face selection operations.
