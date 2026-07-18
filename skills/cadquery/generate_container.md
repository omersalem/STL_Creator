# generate_container.md — CadQuery Container Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate cylindrical containers, threaded canisters, tubes, and cups with optional secure screw-on lids, seals, or click-fit closures using CadQuery.

---

## Required Inputs
- **Inner diameter & height**: Inner size of the storage cavity (mm).
- **Wall thickness**: Outer shell width (typically 2.0mm - 4.0mm).
- **Lid type**: E.g. slip-fit, threaded, snap-fit, or plain.
- **Thread pitch**: Parameter if threaded lid requested.

---

## Engineering Rules
1. **Wall Thickness**:
   - Thin cups: 1.6mm - 2.0mm.
   - Heavy-duty/industrial containers: 3.0mm - 4.0mm.
2. **Threads**:
   - Use coarse, fast-threading profiles (e.g., trapezoidal or buttress threads, pitch >= 2.0mm) for printed canisters. Fine threads (pitch < 1.0mm) are difficult to print.
3. **Draft Angles**:
   - For easy mold release or snug nesting, include a 1 to 2-degree draft angle.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Thread diameter tolerance: Add 0.25mm - 0.4mm clearance on the lid threads relative to the body threads to prevent binding.

---

## Printing Rules
- **Orientation**: Print body mouth-up flat on the print bed. Lids should be printed flat with the threads facing up.
- **Vessel mode**: If a simple hollow cup is requested, recommend printing in "vase mode" / spiralize outline.

---

## CadQuery Coding Rules
- Do not use complex boolean subtraction for threads if it creates non-manifold lines.
- Generate thread profiles using helical sweeps (`cq.Wire.makeHelix(...)`) or simple concentric grooves.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use balanced quality tolerance settings for stl export (`tolerance=0.1`).

---

## Validation Rules
- Verify the container has a closed, solid bottom floor.
- Confirm the inner cavity matches the requested depth.

---

## Repair Strategy
- **Issue**: Sweep operation fails on thread helix.
  - **Resolution**: Check that the thread profile sketch is centered on the helix endpoint. Reduce thread protrusion distance to prevent self-intersection at the inner radius.

---

## Examples

### Threaded Container Canister (Body only)
```python
import os
import cadquery as cq

# Dimensions
inner_radius = 25.0    # mm
height = 60.0          # mm
wall_thick = 2.5       # mm
thread_height = 8.0    # Height of threaded section (mm)
thread_pitch = 3.0     # Thread pitch (mm)

# Computed
outer_radius = inner_radius + wall_thick

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Base canister solid cylinder
body = cq.Workplane("XY").cylinder(height, outer_radius, centered=(True, True, False))

# 2. Cut internal cavity
cavity = cq.Workplane("XY").workplane(offset=wall_thick).cylinder(
    height, inner_radius, centered=(True, True, False)
)
container = body.cut(cavity)

# 3. Add simple slip-fit / thread collar lip at the top face
# Note: For a true threaded canister, a helical sweep is preferred,
# but a simple collar flange is shown here for robust, guaranteed execution.
collar = (
    cq.Workplane("XY")
    .workplane(offset=height)
    .cylinder(thread_height, outer_radius + 1.0, centered=(True, True, False))
    .cut(
        cq.Workplane("XY")
        .workplane(offset=height - 1.0)
        .cylinder(thread_height + 2.0, outer_radius, centered=(True, True, False))
    )
)
container = container.union(collar)

# Export
cq.exporters.export(container, os.path.join(output_dir, 'model.step'))
cq.exporters.export(container, os.path.join(output_dir, 'model.stl'), tolerance=0.1)
```

---

## Common Failure Cases
- **Leakage at corners**: Sharp internal bottom corners can crack or leak. Add a fillet to the bottom inner corner: `.edges("<Z").fillet(1.5)`.
- **Lid too tight**: Failing to apply thread clearances. Always ensure internal and external thread profiles are separated by the standard tolerance gap.
