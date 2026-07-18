# AI STL Studio v2

A beautiful **local-first** companion app that converts text prompts and reference images into professional STL files using **CadQuery** or **Blender** — powered by your AI desktop of choice.

> **No cloud. No API keys. No subscriptions.**  
> AI STL Studio prepares jobs. Your AI desktop executes them.

---

## How It Works

```
You → Enter Prompt → Choose Engine → Click Generate STL
    → Job folder created with all context files
    → Click "Copy AI Command"
    → Paste into Codex Desktop or Antigravity Desktop
    → AI reads the job, generates Python, executes it, saves STL
    → Click "Refresh Status" → Download your STL
```

The app never generates Python code itself. It never contacts AI. It **prepares a job folder** for your AI desktop to execute.

---

## Quick Start

### 1. Start the Backend

```powershell
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Start the Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

---

## Project Structure

```
AI STL Studio/
├── backend/                   # FastAPI backend
│   └── app/
│       ├── api/endpoints.py   # All REST routes
│       ├── core/config.py     # Path constants
│       ├── schemas/           # Pydantic models
│       └── services/          # WorkspaceManager, OutputScanner, SettingsManager
├── frontend/                  # React + TypeScript UI
│   └── src/
│       ├── api/client.ts      # Typed fetch wrapper
│       ├── context/           # AppProvider (backend = source of truth)
│       ├── pages/             # Home, History, GeneratedFiles, Settings, JobDetail
│       └── components/        # JobPanel, Sidebar, InputArea, etc.
├── jobs/                      # Job folders (auto-created)
│   └── job_YYYYMMDD_HHMMSS/
│       ├── workspace.md       # AI reads this FIRST
│       ├── job.json           # Structured metadata
│       ├── status.json        # Live status (pending/running/completed/failed)
│       ├── prompt.md          # User prompt
│       ├── additional.md      # Engineering constraints
│       ├── input/             # Reference images
│       ├── output/            # Final STL/STEP/OBJ files
│       └── artifacts/         # generated.py, execution.log, repair attempts
├── skills/                    # AI skill documents
│   ├── common/                # SYSTEM.md, job_format.md, quality_rules.md
│   ├── cadquery/              # generate_stl.md, repair_job.md, validate_output.md
│   └── blender/               # generate_stl.md, repair_job.md, optimize_mesh.md
├── templates/                 # AI command format documentation
│   ├── codex_command.md
│   └── antigravity_command.md
└── tests/
    └── backend/               # pytest — 19 tests, 100% passing
```

---

## Supported CAD Engines

| Engine | Output | Best For |
|---|---|---|
| **CadQuery** | STL + STEP | Mechanical parts, brackets, enclosures, parametric solids |
| **Blender** | STL + OBJ | Organic shapes, artistic models, complex surfaces |
| **Auto** | Depends | AI picks the best engine for the prompt |

---

## Quality Levels

| Level | Polygon Count | Fillets | Speed |
|---|---|---|---|
| **Fast** | Minimal | None | < 15s |
| **Balanced** | Moderate | Yes | < 60s |
| **Maximum Accuracy** | No limit | Yes (tight) | No limit |

---

## Supported AI Desktops

- **Codex Desktop** — Natural language task execution with file access
- **Antigravity Desktop** — Agent-based task execution with skill system support

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/settings` | Get application settings |
| `POST` | `/api/settings` | Update settings |
| `POST` | `/api/jobs` | Create a new job |
| `GET` | `/api/jobs` | List all jobs |
| `GET` | `/api/jobs/{id}` | Get job details |
| `DELETE` | `/api/jobs/{id}` | Delete a job |
| `GET` | `/api/jobs/{id}/status` | Read live status from disk |
| `GET` | `/api/jobs/{id}/command` | Build clipboard AI command |
| `GET` | `/api/jobs/{id}/outputs` | List output files |
| `GET` | `/api/generated-files` | All generated files across all jobs |

---

## Development

### Run Tests

```powershell
python -m pytest tests/backend/ -v
```

### Lint and Type Check

```powershell
ruff check backend/ tests/
mypy backend/ --explicit-package-bases
```

### Frontend Type Check

```powershell
cd frontend && npx tsc --noEmit
```

---

## Architecture Principles

- **Local first** — all data lives on your filesystem, no database
- **Backend is source of truth** — frontend never stores job data in localStorage
- **No simulation** — job status is read live from `status.json` on disk
- **No streaming** — simple REST API, no WebSockets, no background workers
- **AI-agnostic** — the job folder format works with any AI desktop that can read files
- **Jobs are self-contained** — a job folder contains everything the AI needs to execute it

---

## localStorage Policy

Only UI preferences are stored in localStorage:
- `theme` (dark / light / system)
- `defaultEngine`
- `defaultQuality`
- `preferredAi`
- `outputFolder`

**Job data is never stored in localStorage.** The backend is always the source of truth.
