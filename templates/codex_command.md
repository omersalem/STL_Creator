# Codex Desktop AI Command Template

This document describes the format of the AI command generated for **Codex Desktop** users.

When a user clicks **Copy AI Command** in AI STL Studio and their preferred AI is set to **Codex**, the following command format is copied to the clipboard.

---

## Command Format

```
Use the skill: skills/cadquery/generate_stl.md

Open this job: D:\projects\STL Creator V2\jobs\job_YYYYMMDD_HHMMSS

Steps:
1. Read workspace.md — this is your primary context.
2. Read job.json, prompt.md, additional.md.
3. Read every file inside input/.
4. Engine mode is 'cadquery'. Quality is 'balanced'.
   - If auto: choose the best engine for the task.
   - If cadquery: always use CadQuery. Export STEP + STL.
   - If blender: always use Blender. Export STL (+ OBJ if appropriate).
5. Generate clean, production-quality Python.
6. Save the Python to artifacts/generated.py.
7. Execute it. If execution fails, repair and retry up to 3 times.
   Save each repair to artifacts/repair_attempt_N.py.
8. Save all final output files to output/.
9. Save execution.log to artifacts/.
10. Update status.json to {"status": "completed"} on success,
    or {"status": "failed"} on permanent failure.
```

---

## Usage Instructions for the User

1. Create a job in AI STL Studio by entering a prompt and clicking **Generate STL**.
2. Click **Copy AI Command** on the job panel.
3. Open **Codex Desktop**.
4. Paste the command into the Codex chat input.
5. Codex will read the skill files, analyze the job, and execute it.
6. Return to AI STL Studio and click **Refresh Status** to check progress.
7. When status shows **Completed**, download your STL files from the output section.

---

## Notes

- The job folder path in the command is an absolute Windows path.
- Codex Desktop must have access to the filesystem at that path.
- The skill files (`skills/`) are inside the project root, which Codex can read directly.
- Do not modify the command before pasting — it contains exact file paths.
