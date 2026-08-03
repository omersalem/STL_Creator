# generate_statue.md — Blender Statue Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before modeling.

---

## Mission
Design and generate 3D printable monuments, figurines, and statues with intentional character identity, readable silhouette, expressive pose, decorative pedestal integration, and clean printable surface details using the Blender Python API.

Before modeling, follow the shared Character Design Pipeline:
- Analyze subject identity, age impression, personality, theme, mood, art style, target audience, accessories, and important features.
- Write `artifacts/character_design_sheet.md`.
- Build the statue silhouette from pose, drapery, pedestal, hair/headwear, held objects, and robe/cape masses before fine sculpting.
- Use facial planes, brows, mouth, and head angle to express the intended mood unless a neutral monument is explicitly requested.
- Run visual review before export; do not export a generic figure on a block.

---

## Topology Rules
- Completely closed manifold meshes.
- Avoid internal cavities inside the pedestal or figurine unless intentionally hollowed with drain holes.

---

## Mesh Rules
- Weld the figure mesh to the pedestal.
- Clean up self-intersecting surfaces at the contact boundary to prevent slicing errors.
- Integrate robes, capes, tools, plaques, and symbols as thick sculptural masses rather than thin sheets.

---

## Subdivision Rules
- Apply subdivision surface modifiers to keep organic shapes smooth and aesthetic.
- Levels: `fast` (0-1), `balanced` (2), `accuracy` (3).

---

## Thickness Rules
- Statues must have robust limbs. Maintain a minimum thickness of 3.0mm.
- Ensure robes or drapery are thickened to at least 1.5mm.

---

## Printability Rules
- The statue base must be flat. Pedestals must be robust and act as a heavy counterweight.
- Orient flat with the pedestal facing down on the build plate.
- Use the pedestal and drapery as structural supports for arms, props, robes, and long silhouettes.

---

## Supports
- Outstretched arms, accessories, or chin areas represent overhangs. Enable supports for angles greater than 45 degrees.

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Ensure all modifiers are applied and scale is normalized before export.

---

## Repair Rules
- **Issue**: Loose floating vertices or internal intersecting surfaces in the pedestal.
  - **Resolution**: Use the Voxel Remesh operator or Boolean Intersect clean-ups to weld the pedestal and figure.

---

## Validation Rules
- Verify the statue sits flat on the Z=0 plane.

---

## Optimization Rules
- Decimate high-poly statues to keep vertex counts under 300,000.

---

## Examples

### Classic Statue Base & Pedestal
```python
import bpy
import os

# Setup Scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'
bpy.context.scene.unit_settings.scale_length = 0.001

# Dimensions
pedestal_size = 0.040   # 40mm cube
figure_radius = 0.015   # 15mm sphere representation

# 1. Pedestal Block
bpy.ops.mesh.primitive_cube_add(size=pedestal_size, location=(0, 0, pedestal_size/2.0))
pedestal = bpy.context.active_object
pedestal.name = "Pedestal"

# 2. Add decorative chamfers to the pedestal top
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.bevel(offset=0.003, segments=3)
bpy.ops.object.mode_set(mode='OBJECT')

# 3. Figure Solid (represent with sphere)
bpy.ops.mesh.primitive_uv_sphere_add(radius=figure_radius, location=(0, 0, pedestal_size + figure_radius - 0.003))
figure = bpy.context.active_object
figure.name = "Figurine"

# 4. Join and Weld
bpy.ops.object.select_all(action='DESELECT')
pedestal.select_set(True)
figure.select_set(True)
bpy.context.view_layer.objects.active = pedestal
bpy.ops.object.join()

# Voxel remesh to ensure single closed manifold skin
remesh = pedestal.modifiers.new(name="Remesh", type='REMESH')
remesh.remesh_mode = 'VOXEL'
remesh.voxel_size = 0.0008
bpy.ops.object.modifier_apply(modifier="Remesh")

# Export
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

bpy.ops.wm.stl_export(filepath=os.path.join(output_dir, 'model.stl'))
bpy.ops.wm.obj_export(filepath=os.path.join(output_dir, 'model.obj'))
```
