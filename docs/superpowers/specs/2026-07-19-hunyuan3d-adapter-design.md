# Hunyuan3D Integration Adapter MVP Design

## Status

Proposed design for milestone 4 of the AI-powered STL generation platform.

## Context

Milestone 1 added the shared plugin pipeline layer. Milestone 2 deepened the Parametric CAD pipeline. Milestone 3 deepened the Organic Character pipeline and now produces:

- `artifacts/enhanced_prompt.json`
- `artifacts/enhanced_prompt.md`
- `artifacts/hunyuan_prompt.md`
- `artifacts/blender_cleanup_plan.md`
- `artifacts/printability_checklist.md`

The system still stops at artifact preparation. It does not yet call Hunyuan3D, download models, launch Blender, or generate mesh files.

Hunyuan3D-2 currently exposes two relevant integration modes:

- A local Python package API that loads `Hunyuan3DDiTFlowMatchingPipeline` and returns a mesh object.
- A local API server launched with `python api_server.py --host 0.0.0.0 --port 8080`, with a `/generate` endpoint that returns a mesh file.

The MVP should not import Hunyuan3D model code into the backend process. It should add a small adapter boundary that can talk to a user-managed local Hunyuan3D server when configured, while defaulting to dry-run behavior that writes deterministic request artifacts.

## Goals

- Keep Hunyuan integration plugin-based, local-first, and optional.
- Never send `prompt.md` or raw user prompts to Hunyuan3D.
- Read `artifacts/hunyuan_prompt.md` and `artifacts/enhanced_prompt.json` as the source of truth.
- Add a reusable Hunyuan runner interface with `dry_run` and `api_server` modes.
- Produce deterministic request, response, and error artifacts inside the job folder.
- Copy returned mesh files into `artifacts/` first, then record the mesh path in `job.json["metadata"]["hunyuan"]["mesh_artifact"]`.
- Preserve the existing `WorkspaceManager` job-folder structure.
- Avoid databases, queues, cloud services, or long-running worker orchestration in this milestone.

## Non-Goals

- Do not bundle Hunyuan3D-2 source code into this repository.
- Do not download Hunyuan model weights from the backend.
- Do not launch or manage a GPU server process automatically.
- Do not add a database or background queue.
- Do not run Blender cleanup or STL export in this milestone.
- Do not promise text-to-3D support unless the configured Hunyuan server supports it.
- Do not convert generated meshes to final STL in the backend yet.

## Recommended Approach

Use an adapter boundary around a user-managed local Hunyuan3D API server.

Why this approach:

- It keeps heavy GPU dependencies outside the FastAPI backend.
- It matches the project rule that everything runs locally.
- It is easy to test with a fake HTTP client and does not require real Hunyuan models in CI.
- It preserves the plugin architecture: the character pipeline prepares artifacts, and the Hunyuan adapter consumes them as a separate execution step.

Alternatives considered:

- In-process Python SDK import: simpler call path, but it pulls torch, CUDA, model loading, and Hunyuan package compatibility into the backend runtime.
- Shell command wrapper: useful as a separate future adapter, but harder to test and less structured than an HTTP adapter.
- Full worker queue: better for production, but too much infrastructure for the current no-database local MVP.

## Architecture

Add a small execution layer inside the character plugin boundary:

```text
src/
  agents/
    character/
      hunyuan/
        __init__.py
        adapter.py
        artifacts.py
        config.py
        errors.py
        runner.py
        manifest.json
```

Responsibilities:

- `config.py`: parse local Hunyuan settings from environment variables or a JSON settings file.
- `adapter.py`: implement `HunyuanAdapter` protocol plus `DryRunHunyuanAdapter` and `ApiServerHunyuanAdapter`.
- `artifacts.py`: read source artifacts and write request/response/error artifacts.
- `errors.py`: typed exceptions for missing artifacts, disabled adapter, server errors, and unsupported text mode.
- `runner.py`: job-level helper that can execute the Hunyuan step for an existing organic character job folder.

The backend API can remain unchanged for this milestone. The runner may be called from tests, CLI commands, or a future endpoint. This avoids turning job creation into a blocking GPU inference request.

## Configuration

Use environment variables for the MVP. A future settings milestone may mirror these values into JSON settings:

- `STL_CREATOR_HUNYUAN_MODE`: `dry_run`, `api_server`, or `disabled`.
- `STL_CREATOR_HUNYUAN_API_URL`: default `http://127.0.0.1:8080`.
- `STL_CREATOR_HUNYUAN_TIMEOUT_SECONDS`: default `600`.
- `STL_CREATOR_HUNYUAN_OUTPUT_TYPE`: default `glb`.
- `STL_CREATOR_HUNYUAN_TEXT_SUPPORTED`: default `false`.

Default mode should be `dry_run`. This keeps local development deterministic and prevents accidental model calls.

## Data Flow

```text
Job folder
  |
  | read artifacts/enhanced_prompt.json
  | read artifacts/hunyuan_prompt.md
  v
Hunyuan Request Builder
  |
  | writes artifacts/hunyuan_request.json
  v
Hunyuan Adapter
  |
  | dry_run: writes simulated response
  | api_server: POST /generate to local Hunyuan server
  v
Artifact Writer
  |
  | writes artifacts/hunyuan_response.json
  | writes artifacts/hunyuan_error.json on failure
  | writes artifacts/hunyuan_raw_output.<type> when a mesh is returned
  v
Downstream Blender cleanup milestone
```

## Request Contract

The adapter must build a request from structured artifacts only:

```json
{
  "source": "artifacts/hunyuan_prompt.md",
  "prompt": "printable chibi doctor character...",
  "type": "glb",
  "seed": 1234,
  "num_inference_steps": 5,
  "guidance_scale": 5.0,
  "texture": false
}
```

The request should not include the raw prompt from `prompt.md`.

Allowed reads from `artifacts/enhanced_prompt.json` are whitelisted to:

- `role`
- `role_modifiers`
- `styles`
- `use_case`
- `pose`
- `face_profile`
- `hair_profile`
- `clothing_profile`
- `accessories`
- `printability_constraints`
- `negative_constraints`
- `assumptions`

Do not serialize unknown enhanced-prompt keys into `hunyuan_request.json`. This prevents future raw-prompt audit fields from leaking into the Hunyuan request.

For `api_server` mode:

- If `input/reference.png` exists, send it as base64 `image`.
- Otherwise, if `STL_CREATOR_HUNYUAN_TEXT_SUPPORTED=true`, send the structured prompt as `text`.
- Otherwise, return a typed `UnsupportedHunyuanInputError` with guidance that this Hunyuan server requires image input or a text-to-image bridge.
- Do not silently fall back from structured prompt to raw prompt.

API-server response handling:

- Accept `application/octet-stream`, `model/gltf-binary`, or `application/zip` response bodies as binary mesh artifacts.
- Accept JSON response bodies only when they contain `model_base64`; decode that field to the configured mesh output file.
- Reject JSON responses that only contain a local server path, because backend and Hunyuan server may run in different working directories.
- Write the returned bytes to `artifacts/hunyuan_raw_output.<type>`, where `<type>` comes from `STL_CREATOR_HUNYUAN_OUTPUT_TYPE`.
- Record response `content_type`, byte length, and output path in `artifacts/hunyuan_response.json`.
- Reject empty response bodies and unsupported content types with `HunyuanServerResponseError`.

## Artifact Contract

Always write:

- `artifacts/hunyuan_request.json`

On success write:

- `artifacts/hunyuan_response.json`
- `artifacts/hunyuan_raw_output.glb` or the configured output type when a real mesh is returned

On dry-run success write:

- `artifacts/hunyuan_response.json` with `mode: "dry_run"` and no mesh file

On disabled mode write:

- `artifacts/hunyuan_response.json` with `mode: "disabled"`, `status: "skipped"`, and no mesh file

On failure write:

- `artifacts/hunyuan_error.json`

The response artifact should include:

- `mode`
- `status`
- `source_prompt_path`
- `output_path`
- `content_type`
- `duration_seconds`
- `warnings`

## Job Status Behavior

Do not change `WorkspaceManager.create_job()`. Job creation remains fast and creates artifacts only.

Add a separate execution function:

```python
run_hunyuan_for_job(job_dir: Path, config: HunyuanConfig | None = None) -> HunyuanRunResult
```

Behavior:

- Validate that the job is an organic character job.
- Validate that `artifacts/hunyuan_prompt.md` exists.
- Capture the previous `status.json` value before execution.
- Set `status.json` to `running` while executing.
- On dry-run success, restore the previous status, usually `pending`, because no mesh was generated.
- On disabled mode, restore the previous status and write `artifacts/hunyuan_response.json` with `status: "skipped"`.
- On API success with a mesh, restore the previous status, usually `pending`, because Blender cleanup and STL export still remain.
- On API success with a mesh, append the mesh artifact path to `job.json["generated_outputs"]`.
- On API success with a mesh, write `job.json["metadata"]["hunyuan"]["mesh_artifact"] = "artifacts/hunyuan_raw_output.<type>"`.
- On API success with a mesh, write `job.json["metadata"]["next_step_inputs"]["blender_cleanup_mesh"] = "artifacts/hunyuan_raw_output.<type>"`.
- On success or skipped mode, leave final STL expected outputs unchanged.
- On adapter failure, set `status.json` to `failed` and write `hunyuan_error.json`.

This is intentionally not wired to automatic job creation yet.

## Error Handling

- Missing `hunyuan_prompt.md`: fail with `MissingHunyuanPromptError`.
- Non-character job: fail with `UnsupportedPipelineError`.
- Adapter disabled: write a clear skipped response and restore the previous job status.
- API timeout: write `hunyuan_error.json` with timeout details.
- Non-2xx server response: write status code and response body preview.
- Unsupported text input: write an actionable error explaining that the local server must support text or receive an image.
- Invalid returned mesh bytes: write an error and do not create output artifacts.

## Testing

Add tests for:

- Hunyuan config defaults to `dry_run`.
- Request builder reads `hunyuan_prompt.md`, not `prompt.md`.
- Raw prompt text is not copied into `hunyuan_request.json`.
- Enhanced prompt reads are limited to the whitelisted fields.
- Dry-run writes request and response artifacts.
- API-server mode posts to `/generate` using a fake HTTP client.
- Image mode base64-encodes `input/reference.png`.
- Image input takes precedence over text input when both are possible.
- API-server mode accepts binary mesh responses and JSON `model_base64` responses.
- API-server mode rejects JSON responses that only contain a server-local path.
- Text mode refuses to run when text support is disabled.
- Missing prompt artifact writes a typed failure.
- Job runner restores prior job status on successful intermediate Hunyuan execution.
- Job runner updates `job.json` generated output metadata and next-step metadata on API mesh success.
- Disabled mode writes a skipped response without marking the job failed.
- Job runner marks failed status and writes `hunyuan_error.json` on adapter failure.

Regression checks must preserve:

- `python -m pytest tests/backend/ -v`
- `ruff check backend/ tests/ src/`
- `mypy backend/ src/ --explicit-package-bases`
- `cd frontend && npx tsc --noEmit`

## Acceptance Criteria

- A local dry-run Hunyuan adapter can execute against an existing organic character job folder.
- The adapter never reads `prompt.md` as Hunyuan input.
- The adapter writes deterministic request and response artifacts.
- API-server mode is available behind explicit configuration.
- API-server mode can be tested without a real Hunyuan server.
- Missing server, timeout, and unsupported text-mode errors are recorded as artifacts.
- Hunyuan mesh output paths are recorded in `job.json["metadata"]["hunyuan"]` and `job.json["metadata"]["next_step_inputs"]`.
- Existing CAD and character prompt-pipeline behavior remains unchanged.
- Backend tests, ruff, mypy, and frontend TypeScript checks pass.

## Source References

- Hunyuan3D-2 GitHub repository: https://github.com/Tencent-Hunyuan/Hunyuan3D-2
- Hunyuan3D-2 README notes local code, Gradio, API server, Blender addon, and official site usage.
- Hunyuan3D-2 README documents the local API server command: `python api_server.py --host 0.0.0.0 --port 8080`.
- Hunyuan3D-2 README describes the shape generation output mesh as a `trimesh` object that can be saved to GLB, OBJ, or another supported format.
