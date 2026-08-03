# generate_chibi.md — Blender Chibi Character Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before modeling.

---

## Mission
Design and generate 3D printable chibi-style figures with professional character appeal: oversized expressive heads, memorable silhouettes, cute proportions, identity-specific accessories, and stout print-friendly extremities using the Blender Python API.

Before modeling, follow the shared Character Design Pipeline:
- Analyze character type, age, personality, visual theme, mood, art style, target audience, identity, accessories, and important features.
- Write `artifacts/character_design_sheet.md`.
- Build a silhouette that reads as chibi and as the requested identity before adding details.
- Use large eyes, expressive mouth, cheeks, and eyebrows where appropriate.
- Run visual review before export; do not export a generic cute blob.

---

## Topology Rules
- Completely watertight closed manifold mesh.
- No self-intersecting internal faces between head, hair, eyes, and body.

---

## Mesh Rules
- Weld hair meshes, eyes, and expressions into the skull.
- Join the oversized head, small limbs, and torso using clean Union/Remesh operations to form a single solid skin.
- Attach hats, graduation caps, tools, backpacks, capes, and props to the body, hair, clothing, or base.

---

## Subdivision Rules
- Apply a subdivision modifier to achieve smooth, cute, rounded surfaces.
- Levels: `fast` (1), `balanced` (2), `accuracy` (3).

---

## Thickness Rules
- Because chibi limbs (arms, legs) are short and stout, they are naturally stronger than realistic character models. Maintain a minimum thickness of 2.5mm for joints.
- Hair strands and clothes must have a minimum edge thickness of 1.2mm.

---

## Printability Rules
- Chibi figures have a high center of gravity (large head). Always include a wide, solid stand base (thickness: 3.0mm, diameter: 40mm) to prevent tipping.
- Orient flat with the base plate down.
- Strengthen ankles, neck, tiny hands, hair tips, and accessories before mesh repair.

---

## Supports
- Overhanging heads, hair spikes, and small outstretched arms require support structures. Ensure flat-bottomed head areas have support paths.

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Ensure all modifiers are applied and scale is normalized before export.

---

## Repair Rules
- **Issue**: Mesh intersections between large eyes and head causing slicing gaps.
  - **Resolution**: Use voxel remesh to weld the eyes and head into a single contiguous surface.

---

## Validation Rules
- Verify the center of mass sits securely over the base plate.

---

## Optimization Rules
- Decimate meshes to keep poly count under 80,000 for faster slicing.

---

## Examples

### Cute Chibi Base Figure (Oversized Head & Base Stand)
```python
import bpy
import os

# Setup Scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'
bpy.context.scene.unit_settings.scale_length = 0.001

# Proportions
head_rad = 0.020        # 20mm head (large)
torso_rad = 0.010       # 10mm torso (small)
base_radius = 0.025     # 25mm base
base_height = 0.003

# 1. Base Plate
bpy.ops.mesh.primitive_cylinder_add(radius=base_radius, depth=base_height, location=(0, 0, base_height/2.0))
base = bpy.context.active_object
base.name = "ChibiBase"

# 2. Small Torso
bpy.ops.mesh.primitive_uv_sphere_add(radius=torso_rad, location=(0, 0, base_height + torso_rad - 0.002))
torso = bpy.context.active_object
torso.name = "ChibiTorso"

# 3. Oversized Head
bpy.ops.mesh.primitive_uv_sphere_add(radius=head_rad, location=(0, 0, base_height + 2*torso_rad + head_rad - 0.005))
head = bpy.context.active_object
head.name = "ChibiHead"

# 4. Join and Remesh (Weld)
bpy.ops.object.select_all(action='DESELECT')
base.select_set(True)
torso.select_set(True)
head.select_set(True)
bpy.context.view_layer.objects.active = torso
bpy.ops.object.join()

# Voxel remesh
remesh = torso.modifiers.new(name="Remesh", type='REMESH')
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
