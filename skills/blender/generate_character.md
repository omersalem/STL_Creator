# generate_character.md — Blender Character Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Mission
Design and generate 3D printable humanoid figures and characters with optimized posture, surface details, and correct joints using the Blender Python API (`bpy`).

---

## Topology Rules
- Ensure characters have clean, manifold, closed watertight meshes.
- Avoid loose geometry, internal floating faces, or overlapping polygons inside the body shell.
- Use quadrilaterals (quads) for clean subdivision modifiers where possible.

---

## Mesh Rules
- Join all body segments (head, limbs, torso) into a single unified mesh using boolean operations (`Union`) to prevent inner intersections.
- Smooth transition seams between joints (shoulders, neck, hips).

---

## Subdivision Rules
- Apply a Subdivision Surface modifier (`SUBSURF`) for rendering details.
- Limit subdivision level based on the quality setting in `job.json`:
  - `fast`: 1 level or none.
  - `balanced`: 2 levels.
  - `accuracy`: 3+ levels.

---

## Thickness Rules
- Ensure thin parts (limbs, fingers, weapons, ears) satisfy the minimum print wall thickness of 1.5mm - 2.0mm.
- Scale up limbs or use clothing/armor shells to bulk up thin extremities.

---

## Printability Rules
- The figure must stand flat on its base, or feature a solid integrated circular/hexagonal plate (thickness: 2.0mm - 4.0mm).
- Hollow out large character models to save material, adding venting holes (diameter: 2.5mm) at the bottom.

---

## Supports
- Character limbs (arms, capes, weapon tips) overhang and require support structures.
- Apply a 45-degree angle rule to highlight where support generation is necessary.

---

## Export Rules
- Always export `model.stl` and `model.obj` to `output/`.
- Apply all scale, translation, and rotation transformations (`transform_apply`) before exporting.

---

## Repair Rules
- **Issue**: Non-manifold joints when merging limbs.
  - **Resolution**: Use the voxel remesh operator (`bpy.ops.object.voxel_remesh` or remesh modifier) at a high resolution (voxel size: 0.1mm - 0.5mm) to weld limbs into a single manifold skin.

---

## Validation Rules
- Check vertex and face counts.
- Ensure the character stands completely inside the print volume.

---

## Optimization Rules
- Apply a decimation modifier (`DECIMATE`) if the poly count exceeds 150,000 vertices for balanced mode.

---

## Examples

### Humanoid Character with a Stand Plate (Blender Python API)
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
torso_radius = 0.015    # 15mm
head_radius = 0.010     # 10mm
plate_radius = 0.030    # 30mm
plate_height = 0.003    # 3mm

# 1. Base Plate
bpy.ops.mesh.primitive_cylinder_add(radius=plate_radius, depth=plate_height, vertices=32, location=(0, 0, plate_height/2.0))
plate = bpy.context.active_object
plate.name = "StandPlate"

# 2. Torso
bpy.ops.mesh.primitive_uv_sphere_add(radius=torso_radius, location=(0, 0, plate_height + torso_radius))
torso = bpy.context.active_object
torso.name = "Torso"

# 3. Head
bpy.ops.mesh.primitive_uv_sphere_add(radius=head_radius, location=(0, 0, plate_height + 2*torso_radius + head_radius - 0.002))
head = bpy.context.active_object
head.name = "Head"

# 4. Join and Remesh (Weld joints)
bpy.ops.object.select_all(action='DESELECT')
plate.select_set(True)
torso.select_set(True)
head.select_set(True)
bpy.context.view_layer.objects.active = torso
bpy.ops.object.join()

# Apply voxel remesh to unify the skin
remesh_mod = torso.modifiers.new(name="Remesh", type='REMESH')
remesh_mod.remesh_mode = 'VOXEL'
remesh_mod.voxel_size = 0.001 # 1mm voxel size
bpy.ops.object.modifier_apply(modifier="Remesh")

# Apply scale and rotation
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# Export
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

bpy.ops.wm.stl_export(filepath=os.path.join(output_dir, 'model.stl'))
bpy.ops.wm.obj_export(filepath=os.path.join(output_dir, 'model.obj'))
```
