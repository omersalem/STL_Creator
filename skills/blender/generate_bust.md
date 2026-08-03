# generate_bust.md — Blender Bust Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before modeling.

---

## Mission
Design and generate 3D printable portrait busts with clear character identity, expressive facial design, memorable head-and-shoulders silhouette, classic pedestal integration, and print-ready support angles using the Blender Python API.

Before modeling, follow the shared Character Design Pipeline:
- Analyze subject type, age, personality, visual theme, mood, art style, audience, identity, accessories, and important features.
- Write `artifacts/character_design_sheet.md`.
- Establish silhouette from head shape, hair, ears, hat, collar, shoulders, armor, robe, or pedestal before facial detail.
- Make the face expressive through eyes, mouth, brow, cheek planes, and head angle unless a neutral portrait is explicitly requested.
- Run visual review before export; do not export a generic head on a cylinder.

---

## Topology Rules
- Clean closed manifold mesh.
- Avoid hollow cavities inside the head or neck unless adding venting holes for resin printing.

---

## Mesh Rules
- Weld the shoulders and neck cleanly to the pedestal support column.
- Verify facial mesh features (nose, ears) do not contain self-intersections.
- Merge hair, hats, glasses, masks, collars, jewelry, and shoulder details into the bust shell or pedestal.

---

## Subdivision Rules
- High detail is critical for portrait busts. Apply Subdivision Surface modifiers at high levels:
  - `fast`: 1 level.
  - `balanced`: 2-3 levels.
  - `accuracy`: 3+ levels.

---

## Thickness Rules
- Standardize wall thickness to at least 2.0mm.
- Tapered bust neck junctions must be structural to support the head weight.

---

## Printability Rules
- The pedestal column base must be flat.
- Orient flat with the bottom of the pedestal facing down.
- Strengthen ears, noses, hair overhangs, glasses, collars, and neck transitions.

---

## Supports
- The chin, nose, and ears represent major overhangs. Supports are required for these features.

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Normalize all transforms before export.

---

## Repair Rules
- **Issue**: Non-manifold boundaries in the ears or neck junction.
  - **Resolution**: Use the Voxel Remesh operator to weld surfaces and resolve mesh cracks.

---

## Validation Rules
- Verify the base column is flat at Z=0.

---

## Optimization Rules
- Decimate meshes to keep vertex count under 200,000 for standard printing.

---

## Examples

### Portrait Bust base with Pedestal Mount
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
base_radius = 0.020
base_height = 0.005
column_height = 0.020
shoulder_width = 0.035
head_radius = 0.012

# 1. Pedestal Base
bpy.ops.mesh.primitive_cylinder_add(radius=base_radius, depth=base_height, location=(0, 0, base_height/2.0))
base = bpy.context.active_object
base.name = "BustBase"

# 2. Support Column
bpy.ops.mesh.primitive_cylinder_add(radius=base_radius - 0.005, depth=column_height, location=(0, 0, base_height + column_height/2.0))
column = bpy.context.active_object
column.name = "BustColumn"

# 3. Shoulders Block
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, base_height + column_height + 0.005))
shoulders = bpy.context.active_object
shoulders.name = "BustShoulders"
shoulders.scale = (shoulder_width, 0.012, 0.010)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# 4. Head (Sphere representation)
bpy.ops.mesh.primitive_uv_sphere_add(radius=head_radius, location=(0, 0, base_height + column_height + 0.015 + head_radius))
head = bpy.context.active_object
head.name = "BustHead"

# 5. Join and Remesh (Weld)
bpy.ops.object.select_all(action='DESELECT')
base.select_set(True)
column.select_set(True)
shoulders.select_set(True)
head.select_set(True)
bpy.context.view_layer.objects.active = base
bpy.ops.object.join()

# Voxel remesh to unify the skin
remesh = base.modifiers.new(name="Remesh", type='REMESH')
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
