# repair_job.md — CadQuery Job Repair Skill

> Always read `skills/common/SYSTEM.md` before executing this skill.

---

## Purpose

Analyze and repair a failed CadQuery job. Use this skill when `status.json` shows `"failed"` or when the current repair attempt count is below 3.

---

## Step-by-Step Execution

### Step 1 — Verify Failure State

Read `status.json`. Only proceed if status is `"failed"` or `"running"` (mid-repair).

If status is `"completed"`, there is nothing to repair. Stop.

### Step 2 — Read Job Context

Read in order:
1. `workspace.md`
2. `job.json`
3. `artifacts/generated.py`
4. All existing `artifacts/repair_attempt_N.py` files
5. `artifacts/execution.log` — this is the most important file for diagnosis

### Step 3 — Root Cause Analysis

From `execution.log`, identify:
- The exact error message and traceback
- The file and line number where execution failed
- The type of failure (import error, geometry error, selector error, etc.)

Apply 5-Whys analysis if the error is not immediately clear.

### Step 4 — Generate Repair

Based on root cause:

| Error Type | Fix Strategy |
|---|---|
| `BRep_API: command not done` | Geometry self-intersection — adjust dimensions, reduce feature complexity, check overlap between features |
| `StdFail_NotDone` | Selector returned no geometry — check face/edge selectors, try by index instead of direction |
| `ValueError: Shell is not closed` | Boolean operation left an open shell — verify all boolean inputs are valid closed solids |
| `ImportError` | Missing import — add correct import at top of script |
| `AttributeError` | Wrong method called on object type — verify CadQuery version API |
| Holes not visible | Hole selector wrong — ensure `.faces(">Z").workplane()` is chained before `.hole()` |
| Empty output | Shape not returned from method chain — ensure method chain ends with the correct result |

### Step 5 — Save Repair Attempt

Determine the next attempt number N (1, 2, or 3).
Save the repaired script to `artifacts/repair_attempt_N.py`.

### Step 6 — Execute

Execute `artifacts/repair_attempt_N.py`.

### Step 7 — On Success

Save output files to `output/`.
Update `status.json = completed`.

### Step 8 — On Failure (attempt < 3)

Log to `artifacts/execution.log`.
Return to Step 3 for the next attempt.

### Step 9 — On Failure (attempt = 3)

Update `status.json = failed`.
Do not continue.
