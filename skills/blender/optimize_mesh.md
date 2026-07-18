# optimize_mesh.md — Blender Mesh Optimization Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Purpose

Optimize a Blender mesh for quality, printability, and correct geometry before export.

Use this skill after generating the mesh, before exporting to `output/`.

---

## Optimization Steps

### Step 1 — Switch to Edit Mode and Remove Doubles

```python
import bpy

# Select the target object
obj = bpy.context.active_object
bpy.ops.object.mode_set(mode='EDIT')

# Remove duplicate vertices (merge distance: 0.001mm)
bpy.ops.mesh.remove_doubles(threshold=0.000001)

# Back to object mode
bpy.ops.object.mode_set(mode='OBJECT')
```

### Step 2 — Recalculate Normals

Incorrect normals cause printing artifacts.

```python
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
```

### Step 3 — Check for Non-Manifold Edges

Non-manifold geometry breaks STL export.

```python
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_non_manifold()

# Count selected edges
mesh = obj.data
non_manifold_count = sum(1 for e in mesh.edges if e.select)
print(f"Non-manifold edges: {non_manifold_count}")

bpy.ops.object.mode_set(mode='OBJECT')
```

If non-manifold count > 0, log a warning to `artifacts/execution.log` but do not fail unless the count is very high (> 50 edges on a simple model).

### Step 4 — Apply Scale and Rotation

Always apply before export:

```python
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
```

### Step 5 — Target Polygon Counts by Quality

Read `quality` from `job.json`:

| Quality | Target polygon count |
|---|---|
| fast | Under 5,000 |
| balanced | Under 50,000 |
| accuracy | No limit |

If polygon count exceeds the target for "fast" or "balanced":
- Apply a Decimate modifier to reduce count:

```python
decimate = obj.modifiers.new(name="Decimate", type='DECIMATE')
decimate.ratio = 0.5   # adjust ratio to hit target
bpy.ops.object.modifier_apply(modifier="Decimate")
```

### Step 6 — Final Verification

Log mesh statistics to `artifacts/execution.log`:

```python
mesh = obj.data
print(f"Final vertex count: {len(mesh.vertices)}")
print(f"Final edge count:   {len(mesh.edges)}")
print(f"Final face count:   {len(mesh.polygons)}")
```
