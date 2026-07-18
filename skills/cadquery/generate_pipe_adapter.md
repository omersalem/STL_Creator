# generate_pipe_adapter.md — CadQuery Pipe Adapter Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate functional fluid/air conduit adapters, couplers, reducers, and T-junctions with leak-free clearances using CadQuery.

---

## Required Inputs
- **Inlet Outer/Inner Diameter**: Inner and outer diameter of first connector.
- **Outlet Outer/Inner Diameter**: Inner and outer diameter of second connector.
- **Adapter Type**: Straight, Reducer, elbow (90 deg), or Y/T junction.
- **Transition Length**: Length of the middle transition section.

---

## Engineering Rules
1. **Wall Thickness**:
   - Minimum wall thickness: 2.0mm for small ducts, 3.0mm for plumbing/dust-extraction adapters.
2. **Smooth Transition Flow**:
   - Do not use sudden steps in internal diameter (creates turbulence/clogs). Use lofted transitions (`.loft()`) for smooth airflow or liquid flow.
3. **Flanges**:
   - If hose clamps are to be used, add a retention ridge (bead) at the lip. Height: 0.8mm - 1.2mm, width: 2.0mm - 3.0mm.

---

## Dimension Rules
- All dimensions in millimeters (mm).
- Slide-fit tolerances: Add 0.15mm - 0.25mm to the inner diameter if the coupler fits over an existing PVC/metal pipe.

---

## Printing Rules
- **Orientation**: Print vertically on the widest flange/outlet to avoid support material inside the inner conduit bore.
- **Waterproofing**: Remind users that 3D prints are porous; suggest printing with high perimeters (3 - 5 walls), slightly over-extruding, and coating with epoxy if holding liquids.

---

## CadQuery Coding Rules
- Use `.loft()` to bridge two sketches on offset workplanes.
- Hollow out the lofted shape using `.shell()` or by creating a matching lofted solid and performing a boolean subtraction.

---

## Export Rules
- Export both `model.step` and `model.stl` to `output/`.
- Use balanced quality tolerance settings for stl export (`tolerance=0.1`).

---

## Validation Rules
- Verify the adapter contains a continuous open flow path.
- Check that the loft geometry does not twist or cross self-intersections.

---

## Repair Strategy
- **Issue**: Loft fails because sketch vertices do not align.
  - **Resolution**: Ensure both sketches have the same number of vertices (e.g. both circles) or use `.shell()` on a single solid to create the inner wall, rather than subtracting two lofts.

---

## Examples

### Straight Pipe Reducer (80mm to 50mm Adapter)
```python
import os
import cadquery as cq

# Dimensions
inlet_id = 80.0       # Inlet inner diameter (mm)
inlet_od = 86.0       # Inlet outer diameter (mm)
outlet_id = 50.0      # Outlet inner diameter (mm)
outlet_od = 54.0      # Outlet outer diameter (mm)
connector_len = 25.0  # Length of fitting sleeves (mm)
transition_len = 30.0 # Length of transition cone (mm)

# Output paths
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

# 1. Base solid outer shape (using loft)
base_solid = (
    cq.Workplane("XY")
    .circle(inlet_od/2.0)
    .extrude(connector_len)
    .faces(">Z")
    .workplane()
    .circle(inlet_od/2.0)
    .workplane(offset=transition_len)
    .circle(outlet_od/2.0)
    .loft(ruled=True)
    .faces(">Z")
    .workplane()
    .circle(outlet_od/2.0)
    .extrude(connector_len)
)

# 2. Hollow solid outer shape (using matching internal loft)
inner_solid = (
    cq.Workplane("XY")
    .workplane(offset=-1.0) # ensure clean cut
    .circle(inlet_id/2.0)
    .extrude(connector_len + 1.0)
    .faces(">Z")
    .workplane()
    .circle(inlet_id/2.0)
    .workplane(offset=transition_len)
    .circle(outlet_id/2.0)
    .loft(ruled=True)
    .faces(">Z")
    .workplane()
    .circle(outlet_id/2.0)
    .extrude(connector_len + 2.0) # ensure clean cut
)

# Subtract inner bore from outer solid
adapter = base_solid.cut(inner_solid)

# Export
cq.exporters.export(adapter, os.path.join(output_dir, 'model.step'))
cq.exporters.export(adapter, os.path.join(output_dir, 'model.stl'), tolerance=0.1)
```

---

## Common Failure Cases
- **Boolean cut failure**: When the inner cutting solid does not pierce beyond the outer solid endpoints, leaving thin membranes. Always offset cut cylinders by 1.0mm - 2.0mm outside the solid boundary.
- **Loft twisting**: Occurs if workplanes are rotated. Keep local coordinate alignments consistent across the lofting stack.
