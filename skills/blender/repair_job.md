# repair_job.md — Blender Job Repair Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Purpose

Analyze and repair a failed Blender job. Use this skill when `status.json` shows `"failed"` or when the current repair attempt count is below 3.

---

## Step-by-Step Execution

### Step 1 — Verify Failure State

Read `status.json`. Only proceed if status is `"failed"` or `"running"` (mid-repair).

### Step 2 — Read Job Context

Read in order:
1. `workspace.md`
2. `job.json`
3. `artifacts/generated.py`
4. All existing `artifacts/repair_attempt_N.py` files
5. `artifacts/execution.log` — primary diagnostic source

### Step 3 — Root Cause Analysis

From `execution.log`, identify the error type and line number.

| Error Type | Fix Strategy |
|---|---|
| `AttributeError: 'Context' object has no attribute 'active_object'` | No object active — add `bpy.context.view_layer.objects.active = obj` |
| `RuntimeError: Operator poll failed` | Wrong context mode — add `bpy.ops.object.mode_set(mode='OBJECT')` |
| `TypeError: No module named 'bpy'` | Script not run in Blender — ensure execution is `blender --background --python script.py` |
| STL file 0 bytes | Object not selected for export — ensure object is selected and visible |
| `KeyError: 'Object'` | Object reference broken — re-select by name: `obj = bpy.data.objects['ObjectName']` |
| Modifier apply fails | Wrong mode — switch to Object mode before applying: `bpy.ops.object.mode_set(mode='OBJECT')` |
| `bpy.ops.wm.stl_export` not found | Old Blender API — use `bpy.ops.export_mesh.stl()` for Blender < 3.x |
| Scale issues (model too small) | Unit scale not set — add `bpy.context.scene.unit_settings.scale_length = 0.001` |

### Step 4 — Generate Repair

Fix the identified issue. Do not rewrite the entire script unless necessary — make the minimum change that resolves the root cause.

Save to `artifacts/repair_attempt_N.py`.

### Step 5 — Execute

```bash
blender --background --python artifacts/repair_attempt_N.py
```

### Step 6 — On Success

Save to `output/`. Update `status.json = completed`.

### Step 7 — On Failure (attempt < 3)

Log error. Generate next repair attempt.

### Step 8 — On Failure (attempt = 3)

Update `status.json = failed`. Stop.
