# generate_toy.md — Blender Toy Generation Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.
> Read `skills/blender/character_design_pipeline.md` when the toy is a character, creature, animal, action figure, mascot, or miniature.

---

## Mission
Design and generate 3D printable toys, action figures, mascots, and puzzle blocks with robust parts, durable joints, strong visual identity, and smooth child-safe rounded corners using the Blender Python API.

For character toys and action figures:
- Analyze character type, age impression, personality, visual theme, mood, art style, target audience, identity, accessories, and important features.
- Write `artifacts/character_design_sheet.md`.
- Build a toy-like silhouette from head shape, costume, prop, pose, backpack, helmet, animal ears, or base before adding details.
- Use expressive faces and appealing proportions.
- Run visual review before export; do not export a generic rounded toy body.

---

## Topology Rules
- Robust closed manifold meshes.
- Avoid thin details that could snap or create sharp edges.

---

## Mesh Rules
- Weld all joints or model precise assembly clearances (0.3mm - 0.4mm gap) if the toy features articulating joints.
- All outer edges must be filleted or chamfered.
- For static character toys, merge all accessories into the body or base unless the design intentionally uses safe assembly parts.

---

## Subdivision Rules
- Smooth, child-safe surfaces are important. Apply Subdivision modifiers:
  - `fast`: 1 level.
  - `balanced`: 2 levels.
  - `accuracy`: 3 levels.

---

## Thickness Rules
- Walls and limbs must be thick. Minimum thickness: 3.0mm.
- Connecting axles or snap joints must be at least 4.0mm in diameter to prevent breaking.

---

## Printability Rules
- Orient parts to minimize supports.
- Add flat bottom areas to allow toys to stand upright.
- Strengthen hands, ankles, ears, hair, props, and costume details for child-safe durability.

---

## Supports
- Flat-bottomed bodies should be oriented to print without support structures. Overhanging limbs require support paths.

---

## Export Rules
- Export `model.stl` and `model.obj` to `output/`.
- Apply scale and rotation before export.

---

## Repair Rules
- **Issue**: Loose parts or gaps in assembly joints.
  - **Resolution**: Use the solidify modifier or adjust offset parameters to ensure connection tabs are thick and merge cleanly.

---

## Validation Rules
- Verify joint fit clearances.

---

## Optimization Rules
- Decimate complex surfaces to keep face count under 60,000 for fast slicing.

---

## Examples

### Toy Car Body (Blender Python API)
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
car_len = 0.060
car_width = 0.030
car_height = 0.020
wheel_radius = 0.008
wheel_thick = 0.005

# 1. Main Car Chassis Box
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, car_height/2.0 + 0.003))
chassis = bpy.context.active_object
chassis.name = "Chassis"
chassis.scale = (car_len, car_width, car_height)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# Bevel chassis edges to make it round and child-safe
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.bevel(offset=0.004, segments=4)
bpy.ops.object.mode_set(mode='OBJECT')

# 2. Add Wheel Axle Cutouts (represented with cylinders)
# For this simplified model, we will join the wheels directly to the body for solid printing
wheels = []
wheel_positions = [(-car_len/3.0, -car_width/2.0), (-car_len/3.0, car_width/2.0),
                   (car_len/3.0, -car_width/2.0), (car_len/3.0, car_width/2.0)]

for i, (wx, wy) in enumerate(wheel_positions):
    # Add cylinder wheel
    bpy.ops.mesh.primitive_cylinder_add(radius=wheel_radius, depth=wheel_thick, location=(wx, wy, wheel_radius), rotation=(1.5708, 0, 0))
    wheel = bpy.context.active_object
    wheel.name = f"Wheel_{i}"
    wheels.append(wheel)

# 3. Join all parts into one robust toy solid
bpy.ops.object.select_all(action='DESELECT')
chassis.select_set(True)
for w in wheels:
    w.select_set(True)
bpy.context.view_layer.objects.active = chassis
bpy.ops.object.join()

# Voxel remesh to seal the seams completely
remesh = chassis.modifiers.new(name="Remesh", type='REMESH')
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
