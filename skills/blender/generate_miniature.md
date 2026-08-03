# generate_miniature.md — Blender Miniature Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before modeling.

---

## Mission
Design and generate 3D printable tabletop miniatures with dramatic readable silhouettes, expressive character identity, exaggerated details, thick extremities, and integrated bases using the Blender Python API.

Before modeling, follow the shared Character Design Pipeline:
- Analyze character/creature type, age impression, personality, visual theme, mood, art style, target audience, main identity, accessories, and important features.
- Write `artifacts/character_design_sheet.md`.
- Establish the miniature silhouette from pose, weapon mass, shield, cloak, armor, hair, creature anatomy, or base terrain before small details.
- Exaggerate the face and accessories enough to read at 28mm - 40mm scale.
- Run visual review before export; do not export a generic miniature with unreadable gear.

---

## Topology Rules
- Watertight closed manifold mesh.
- No tiny disconnected mesh islands (such as floating accessories or weapon parts).

---

## Mesh Rules
- Weld weapons, shields, hair, and armor plates into the main miniature skin using voxel remeshing.
- Verify the contact points between paws/boots and the base stand are solid.
- Attach weapons and banners to hands, arms, capes, backpack, terrain, or base with thick contact points.

---

## Subdivision Rules
- For 32mm miniatures, micro-details can be lost. Keep subdivisions clean:
  - `fast`: none.
  - `balanced`: 1-2 levels.
  - `accuracy`: 2-3 levels.

---

## Thickness Rules
- **CRITICAL**: Realistic proportions snap when scaled down to 32mm. Arms, weapons (swords, bows), and capes must be exaggerated to at least 1.5mm - 2.0mm thickness in the final CAD model.
- Swords should be modeled as thick blades, not paper-thin sheets.

---

## Printability Rules
- Integrate a solid base stand (thickness: 2.0mm - 3.0mm, diameter: 25mm).
- Orient the model vertically with the base stand flat on the bed.
- Strengthen wrists, ankles, weapon shafts, horns, tails, banners, and capes before export.

---

## Supports
- Miniature parts (weapons, outstretched arms) require supports. Optimize angles to make supports easy to peel without damaging delicate features.

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Apply all transforms before export.

---

## Repair Rules
- **Issue**: Sword blade or spear shaft is too thin and disappears during slicing.
  - **Resolution**: Select the weapon vertices in edit mode and expand them using the shrink/fatten tool, or apply a solidify/voxel remesh process to bulk up the structure.

---

## Validation Rules
- Verify the miniature's dimensions match the target scale (typically 30mm - 40mm total height).

---

## Optimization Rules
- Decimate high-resolution sculpts to keep face count under 100,000 for standard slicing.

---

## Examples

### 32mm Miniature base with thick weapon (Sword)
```python
import bpy
import os

# Setup Scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'
bpy.context.scene.unit_settings.scale_length = 0.001

# Dimensions (32mm Scale)
base_radius = 0.0125    # 25mm diameter base
base_height = 0.0025    # 2.5mm base height
torso_height = 0.012
head_radius = 0.004
sword_length = 0.015
sword_thickness = 0.0018 # Thickened for printability (1.8mm)

# 1. Base Plate
bpy.ops.mesh.primitive_cylinder_add(radius=base_radius, depth=base_height, location=(0, 0, base_height/2.0))
base = bpy.context.active_object
base.name = "MiniBase"

# 2. Torso & Head
bpy.ops.mesh.primitive_cylinder_add(radius=0.004, depth=torso_height, location=(0, 0, base_height + torso_height/2.0))
torso = bpy.context.active_object
torso.name = "MiniBody"

bpy.ops.mesh.primitive_uv_sphere_add(radius=head_radius, location=(0, 0, base_height + torso_height + head_radius))
head = bpy.context.active_object
head.name = "MiniHead"

# 3. Thickened Sword (represented with scaled cube)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.008, 0.008, base_height + torso_height/2.0))
sword = bpy.context.active_object
sword.name = "MiniSword"
sword.scale = (sword_thickness, 0.004, sword_length)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# 4. Join and Remesh (Weld)
bpy.ops.object.select_all(action='DESELECT')
base.select_set(True)
torso.select_set(True)
head.select_set(True)
sword.select_set(True)
bpy.context.view_layer.objects.active = base
bpy.ops.object.join()

# Voxel remesh
remesh = base.modifiers.new(name="Remesh", type='REMESH')
remesh.remesh_mode = 'VOXEL'
remesh.voxel_size = 0.0004 # High detail remesh (0.4mm voxels)
bpy.ops.object.modifier_apply(modifier="Remesh")

# Export
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, '..', 'output')
os.makedirs(output_dir, exist_ok=True)

bpy.ops.wm.stl_export(filepath=os.path.join(output_dir, 'model.stl'))
bpy.ops.wm.obj_export(filepath=os.path.join(output_dir, 'model.obj'))
```
---

## Common Failure Cases
- **Thin weapons snaps off**: Scaling sword profiles below 1.2mm. Maintain minimum thickness rules.
- **Detached boots**: Miniatures boots not fully intersecting the base stand. Always overlap boots with the base plate by at least 0.5mm before welding.
