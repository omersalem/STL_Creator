# generate_sculpt.md — Blender Sculpt Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate 3D printable organic sculpted meshes, textures, relief carvings, and free-form artistic shapes using the Blender Python API.

---

## Topology Rules
- Clean closed manifold mesh.
- No self-intersecting loops or overlapping geometry vertices on the surface.

---

## Mesh Rules
- Surface features must merge seamlessly with the backing plate or core body.
- Avoid loose floating particles on the sculpt.

---

## Subdivision Rules
- Organic sculpting requires high mesh density. Apply Multiresolution or Subdivision modifiers:
  - `fast`: 1 level.
  - `balanced`: 2 levels.
  - `accuracy`: 3+ levels.

---

## Thickness Rules
- All fine features (hair locks, decorative scrolls, clothing folds) must have a minimum thickness of 1.5mm.
- Ensure thin walls are solidified.

---

## Printability Rules
- Orient the flat surface of the sculpt backing plate down on the bed.
- Ensure overhang angles do not exceed 45 degrees where possible to avoid supports.

---

## Supports
- Flat relief sculpts do not require supports if printed flat. For 3D organic sculpts, enable supports for overhangs.

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Ensure all modifiers are applied and scale is normalized before export.

---

## Repair Rules
- **Issue**: Non-manifold mesh surface with holes after complex sculpting.
  - **Resolution**: Use the Voxel Remesh operator or apply a Shrinkwrap modifier to wrap the organic details onto a clean base solid mesh.

---

## Validation Rules
- Verify the mesh is closed with no open boundaries.

---

## Optimization Rules
- High-poly sculpts can contain millions of polygons. Decimate to keep the STL file size under 50MB.

---

## Examples

### Texturised Relief Sculpt Plate
```python
import bpy
import os
import math

# Setup Scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'
bpy.context.scene.unit_settings.scale_length = 0.001

# Dimensions
plate_width = 0.060
plate_height = 0.040
plate_thick = 0.004

# 1. Base Plate
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, plate_thick/2.0))
plate = bpy.context.active_object
plate.name = "SculptPlate"
plate.scale = (plate_width, plate_height, plate_thick)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# Subdivide the top face of the plate to allow displacement
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.subdivide(number_cuts=10)
bpy.ops.object.mode_set(mode='OBJECT')

# 2. Add an organic displacement wave to the surface
displace_mod = plate.modifiers.new(name="WaveDisplace", type='DISPLACE')
# Create texture
tex = bpy.data.textures.new("WaveTex", type='WOOD')
tex.noise_basis = 'BLENDER_ORIGINAL'
displace_mod.texture = tex
displace_mod.strength = 0.002
displace_mod.direction = 'Z'

# Apply modifiers
bpy.ops.object.modifier_apply(modifier="WaveDisplace")

# Apply scale and rotation
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# Export
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

bpy.ops.wm.stl_export(filepath=os.path.join(output_dir, 'model.stl'))
bpy.ops.wm.obj_export(filepath=os.path.join(output_dir, 'model.obj'))
```
