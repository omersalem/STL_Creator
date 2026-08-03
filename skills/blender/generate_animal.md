# generate_animal.md — Blender Animal Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before modeling.

---

## Mission
Design and generate 3D printable animal figures with species-specific silhouettes, expressive appeal, stable print bed orientation, and printable proportions using the Blender Python API.

Before modeling, follow the shared Character Design Pipeline:
- Analyze species, age impression, personality, visual theme, mood, art style, target audience, identity, accessories, and important features.
- Write `artifacts/character_design_sheet.md`.
- Establish the animal silhouette from ears, snout, tail, wing shape, body posture, mane, fins, or markings before small details.
- Use expressive eyes, mouth, brows/eyelids, and head tilt where appropriate.
- Run visual review before export; do not export a generic quadruped cylinder.

---

## Topology Rules
- Watertight mesh with no holes.
- Avoid loose isolated vertices or open edges at the bottom of the paws.

---

## Mesh Rules
- All four legs and tail must weld cleanly with the torso.
- Ensure animal ears and snout have closed, thick volumes rather than zero-thickness sheet meshes.
- Accessories such as collars, bows, saddles, armor, or name tags must be integrated into the body or base.

---

## Subdivision Rules
- Apply Subdivision Surface modifiers to smooth out low-poly organic block shapes.
- Level bounds: `fast` (none), `balanced` (1-2 levels), `accuracy` (3 levels).

---

## Thickness Rules
- Animal paws, legs, and tails are common break points. Maintain a minimum thickness of 2.0mm.
- Thicken details such as bird beaks and wings.

---

## Printability Rules
- Orient the animal standing flat on all four legs.
- Add horizontal base support connections if the limbs are thin or long.
- Prefer sitting, curled, perched, or base-integrated poses when legs, tails, fins, or wings would become fragile.

---

## Supports
- The animal underbelly, throat, and chin represent severe overhangs. Ensure support generation is enabled or design self-supporting angles (e.g. sitting animal poses).

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Apply all transforms before export.

---

## Repair Rules
- **Issue**: Zero-thickness animal ears or tail causing sliced layer gaps.
  - **Resolution**: Apply a solidify modifier (`SOLIDIFY`) to zero-thickness faces with a thickness setting >= 1.5mm.

---

## Validation Rules
- Verify the mesh is closed and normal vectors point outwards.

---

## Optimization Rules
- Decimate meshes to keep file sizes within 40MB.

---

## Examples

### Four-Legged Animal Base Mesh (Blender Python API)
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
body_len = 0.040
body_rad = 0.015
leg_rad = 0.004
leg_len = 0.020

# 1. Torso
bpy.ops.mesh.primitive_cylinder_add(radius=body_rad, depth=body_len, location=(0, 0, leg_len + body_rad), rotation=(0, 1.5708, 0))
torso = bpy.context.active_object
torso.name = "Body"

# 2. Add 4 legs
legs = []
offsets = [(-body_len/3.0, -body_rad/1.5), (-body_len/3.0, body_rad/1.5), 
           (body_len/3.0, -body_rad/1.5), (body_len/3.0, body_rad/1.5)]

for i, (ox, oy) in enumerate(offsets):
    bpy.ops.mesh.primitive_cylinder_add(radius=leg_rad, depth=leg_len, location=(ox, oy, leg_len/2.0))
    leg = bpy.context.active_object
    leg.name = f"Leg_{i}"
    legs.append(leg)

# 3. Join & Weld
bpy.ops.object.select_all(action='DESELECT')
torso.select_set(True)
for leg in legs:
    leg.select_set(True)
bpy.context.view_layer.objects.active = torso
bpy.ops.object.join()

# Voxel remesh to seal joints
remesh = torso.modifiers.new(name="Remesh", type='REMESH')
remesh.remesh_mode = 'VOXEL'
remesh.voxel_size = 0.001
bpy.ops.object.modifier_apply(modifier="Remesh")

# Export
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

bpy.ops.wm.stl_export(filepath=os.path.join(output_dir, 'model.stl'))
bpy.ops.wm.obj_export(filepath=os.path.join(output_dir, 'model.obj'))
```
