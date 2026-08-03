# generate_creature.md — Blender Creature Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Always read `skills/blender/character_design_pipeline.md` before modeling.

---

## Mission
Design and generate 3D printable fantasy creatures, monsters, dragons, and multi-limbed models with strong creature-design identity, readable silhouettes, expressive faces, and printable anatomy using the Blender Python API.

Before modeling, follow the shared Character Design Pipeline:
- Analyze species, age impression, personality, mood, visual theme, art style, audience, main identity, accessories, and important features.
- Write `artifacts/character_design_sheet.md`.
- Establish a creature silhouette from head shape, horns, wings, tail, posture, claws, armor, scales, or base integration before adding surface details.
- Make the face feel alive through eyes, brow planes, mouth shape, snout, jaw, or mask design.
- Run visual review before export; do not export a generic monster body with random spikes.

---

## Topology Rules
- Verify the manifold property across complex creature topologies (such as wings, claws, horns, spikes).
- Do not leave open faces at the tip of claws or horns.

---

## Mesh Rules
- Overlapping scales, teeth, and claws must be unified with the main body mesh.
- Smooth transitions between joint segments and skin surfaces.
- Wings, horns, tails, spikes, and claws must be thick stylized forms connected to the body or base.

---

## Subdivision Rules
- Apply subdivision modifiers to achieve smooth skin/muscle contours.
- Levels: `fast` (0), `balanced` (1-2), `accuracy` (3).

---

## Thickness Rules
- Horns, wings, tails, and claws must have a minimum cross-sectional thickness of 1.5mm - 2.5mm to avoid snapping off.

---

## Printability Rules
- Arrange the pose to maximize contact with the print bed, or add custom thick organic base structures.
- Scale wings to be thicker than 2mm.
- Avoid long unsupported tails, wings, horns, or tentacles; curl or connect them back into the body/base where possible.

---

## Supports
- Creatures often feature wings, tails, or spikes extending outwards. Supports are mandatory for these overhangs.

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Ensure all modifiers are applied and scale is normalized before export.

---

## Repair Rules
- **Issue**: Non-manifold self-intersection of wing membranes or scales.
  - **Resolution**: Use the voxel remesh modifier or boolean clean-up operators to merge the overlapping components.

---

## Validation Rules
- Verify there are no loose edges or disconnected geometry.

---

## Optimization Rules
- Decimate meshes to keep vertex count under 250,000.

---

## Examples

### Dragon/Monster Spine Segment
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
spine_length = 0.050
spikes_count = 5

# 1. Base spine body
bpy.ops.mesh.primitive_cylinder_add(radius=0.010, depth=spine_length, location=(0, 0, 0.010), rotation=(0, 1.5708, 0))
body = bpy.context.active_object
body.name = "SpineBody"

# 2. Add Spikes/Horns
spikes = []
for i in range(spikes_count):
    x_pos = -spine_length/2.0 + (i + 0.5) * (spine_length / spikes_count)
    # Add cone spike
    bpy.ops.mesh.primitive_cone_add(radius1=0.003, radius2=0, depth=0.015, location=(x_pos, 0, 0.025))
    spike = bpy.context.active_object
    spike.name = f"Spike_{i}"
    spikes.append(spike)

# 3. Join & Weld
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
for s in spikes:
    s.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()

# Voxel remesh to seal spikes to the spine
remesh = body.modifiers.new(name="Remesh", type='REMESH')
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
