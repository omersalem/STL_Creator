# Antigravity Desktop AI Command Template

This document describes the format of the AI command generated for **Antigravity Desktop** users.

When a user clicks **Copy AI Command** in AI STL Studio and their preferred AI is set to **Antigravity**, the following command format is copied to the clipboard.

---

## Command Format

```
Use skill: skills/cadquery/generate_stl.md

Job folder: D:\projects\STL Creator V2\jobs\job_YYYYMMDD_HHMMSS

1. Read workspace.md first.
2. Read job.json, prompt.md, additional.md.
3. Read all files in input/.
4. Engine mode: cadquery. Quality: balanced.
5. Generate production-quality Python for the selected engine.
6. Save generated Python to artifacts/generated.py.
7. Execute the Python. If it fails, repair and retry up to 3 times.
   Save each repair attempt as artifacts/repair_attempt_N.py.
8. Save final deliverables (STL, STEP, OBJ) to output/.
9. Save execution.log to artifacts/.
10. Update status.json: {"status": "completed"} or {"status": "failed"}.
```

---

## Usage Instructions for the User

1. Create a job in AI STL Studio by entering a prompt and clicking **Generate STL**.
2. Click **Copy AI Command** on the job panel.
3. Open **Antigravity Desktop**.
4. Create a new task or open the chat.
5. Paste the command and submit.
6. Antigravity will read the skill files and execute the engineering task as an agent.
7. Return to AI STL Studio and click **Refresh Status** to check progress.
8. When status shows **Completed**, download your STL files from the output section.

---

## Notes

- The job folder path in the command is an absolute Windows path.
- Antigravity Desktop reads skill files from the `skills/` directory automatically.
- Antigravity will use its sub-agent system to execute the Python and verify outputs.
- The `workspace.md` file inside the job folder is the Antigravity agent's primary context document.
- Do not modify the command before pasting — it contains exact file paths.
