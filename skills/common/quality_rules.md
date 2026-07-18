# quality_rules.md — Code Quality Standards by Level

> Always read `skills/common/SYSTEM.md` before this file.

The `quality` field in `job.json` controls the level of geometric detail and execution time.

---

## Quality Levels

### Fast

Goal: **speed and minimal file size**.

- Minimize polygon count.
- Use the lowest tessellation settings the engine allows.
- Skip fillets and chamfers unless explicitly requested.
- Skip smooth curves — use faceted approximations.
- Target execution time: under 15 seconds.
- **CadQuery**: `exporters.export(result, 'output/model.stl', tolerance=0.5, angularTolerance=0.3)`
- **Blender**: minimal subdivision, no smooth shading, keep face count under 5,000.

### Balanced

Goal: **standard engineering quality** suitable for most 3D prints.

- Moderate polygon count — enough for accurate geometry without excess.
- Include fillets and chamfers where structurally relevant.
- Use smooth curves for circular features.
- Target execution time: under 60 seconds.
- **CadQuery**: `exporters.export(result, 'output/model.stl', tolerance=0.1, angularTolerance=0.1)`
- **Blender**: medium subdivision (2–3 levels), smooth shading where appropriate, face count under 50,000.

### Maximum Accuracy (accuracy)

Goal: **highest possible geometric fidelity**.

- Maximum tessellation — do not limit polygon count.
- All fillets, chamfers, and smooth surfaces fully resolved.
- Tight dimensional tolerances.
- Target execution time: no limit.
- **CadQuery**: `exporters.export(result, 'output/model.stl', tolerance=0.01, angularTolerance=0.02)`
- **Blender**: maximum subdivision, smooth shading everywhere, no face count limit.

---

## General Code Quality Rules (all levels)

### Naming Conventions

Use descriptive variable names that match the physical geometry:

```python
# CORRECT
width = 80.0       # mm — overall bracket width
height = 45.0      # mm — overall bracket height
thickness = 6.0    # mm — wall thickness
hole_diameter = 5.0  # mm — mounting hole diameter
hole_margin = 10.0   # mm — hole center distance from edges

# WRONG
a = 80.0
b = 45.0
t = 6.0
h = 5.0
```

### Comments

Every geometry operation must have a comment explaining what it does:

```python
# Create the base plate as a flat rectangular solid
base = cq.Workplane("XY").box(width, height, thickness)

# Add mounting holes at all four corners
base = base.faces(">Z").workplane().rect(width - 2 * hole_margin, height - 2 * hole_margin, forConstruction=True)
base = base.vertices().hole(hole_diameter)
```

### File Paths

Never hardcode absolute paths. Always write to the `output/` folder relative to the job:

```python
import os

# Correct: use relative path or construct from job folder
output_dir = os.path.join(os.path.dirname(__file__), '..', 'output')
stl_path = os.path.join(output_dir, 'model.stl')
step_path = os.path.join(output_dir, 'model.step')

# Wrong:
# cq.exporters.export(result, 'C:/Users/User/Desktop/model.stl')
```

---

## CadQuery-Specific Rules

- Always import: `import cadquery as cq`
- Always export STEP and STL for CadQuery jobs.
- Use `cq.exporters.export()` for all exports.
- Set tolerance parameters based on quality level (see above).
- Do not use `cq.Assembly.save()` for STL — use `cq.exporters.export()`.

## Blender-Specific Rules

- Always run in headless mode (`blender --background --python script.py`).
- Clear the scene at the start of every script:
  ```python
  import bpy
  bpy.ops.object.select_all(action='SELECT')
  bpy.ops.object.delete()
  ```
- Set units to millimeters:
  ```python
  bpy.context.scene.unit_settings.system = 'METRIC'
  bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'
  bpy.context.scene.unit_settings.scale_length = 0.001
  ```
- Always apply scale and rotation before export:
  ```python
  bpy.ops.object.select_all(action='SELECT')
  bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
  ```
- Export STL using `bpy.ops.wm.stl_export()`.
- Export OBJ using `bpy.ops.wm.obj_export()` (for complex organic topology).
