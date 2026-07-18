# job_format.md — Job Folder Reference

> Always read `skills/common/SYSTEM.md` before this file.

This document describes the complete structure of every AI STL Studio job folder.

---

## Folder Structure

```
jobs/job_YYYYMMDD_HHMMSS/
├── workspace.md       <- Read FIRST. Human-readable summary for AI.
├── job.json           <- Structured metadata. Read-only.
├── status.json        <- Live status. Update this during execution.
├── prompt.md          <- User prompt. Read-only.
├── additional.md      <- Engineering instructions. Read-only.
├── input/             <- Reference images and assets. Read-only.
├── output/            <- FINAL deliverables only.
└── artifacts/         <- ALL intermediate files.
```

---

## workspace.md

- The **primary entry point** for the AI.
- Always read this before `job.json`.
- Contains a Markdown table summarizing the job metadata.
- Contains the prompt and additional instructions in readable form.
- Lists input files and expected outputs.

---

## job.json — Field Reference

```json
{
  "id": "job_20240715_161000",
  "created_at": "2024-07-15T16:10:00",
  "status": "pending",
  "preferred_ai": "codex",
  "engine_mode": "auto",
  "selected_engine": null,
  "quality": "balanced",
  "prompt": "The user's main request.",
  "additional_instructions": "Extra engineering constraints.",
  "input_files": ["input/reference.png"],
  "expected_outputs": ["model.step", "model.stl"],
  "generated_outputs": [],
  "metadata": {}
}
```

| Field | Type | Description |
|---|---|---|
| `id` | string | Unique job identifier (timestamp-based) |
| `created_at` | ISO 8601 | Job creation timestamp |
| `status` | string | Current job status (see status.json) |
| `preferred_ai` | string | "codex" or "antigravity" |
| `engine_mode` | string | "auto", "cadquery", or "blender" |
| `selected_engine` | string or null | Filled in by AI if auto was chosen |
| `quality` | string | "fast", "balanced", or "accuracy" |
| `prompt` | string | The user's main request |
| `additional_instructions` | string | Extra engineering constraints |
| `input_files` | list | Relative paths to input/ files |
| `expected_outputs` | list | Expected output filenames |
| `generated_outputs` | list | Actual output filenames (filled by AI) |
| `metadata` | object | Reserved for future use |

---

## status.json — Valid Values

```json
{ "status": "pending" }
```

| Status | Meaning |
|---|---|
| `pending` | Job created, waiting for AI to start |
| `running` | AI is actively processing |
| `completed` | All output files saved successfully |
| `failed` | Execution failed after 3 repair attempts |
| `cancelled` | Job was manually cancelled |

---

## input/

Contains files uploaded by the user:
- `reference.png` — uploaded sketch or reference image
- Any other assets provided at job creation time

**Never write to this directory.**

---

## output/

Contains **only final deliverables**:
- `model.stl` — primary STL export
- `model.step` — STEP export (CadQuery only)
- `model.obj` — OBJ export (Blender complex meshes)
- `preview.png` — rendered preview image (optional)

**Never write intermediate or temporary files here.**

---

## artifacts/

Contains all intermediate files generated during execution:
- `generated.py` — the primary generated Python script
- `repair_attempt_1.py` — first repair attempt (if needed)
- `repair_attempt_2.py` — second repair attempt (if needed)
- `repair_attempt_3.py` — third repair attempt (if needed)
- `execution.log` — full stdout/stderr from script execution
- `validation_report.md` — output validation results (optional)
- `analysis.md` — geometry analysis notes (optional)
