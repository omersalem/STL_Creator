# Hunyuan3D Adapter MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an optional local Hunyuan3D adapter that consumes character prompt artifacts, writes deterministic request/response/error artifacts, and supports dry-run plus local API-server execution without importing Hunyuan3D model code.

**Architecture:** Keep the adapter inside the organic character plugin boundary under `src/agents/character/hunyuan/`. The adapter reads job-folder artifacts produced by the character pipeline, never reads `prompt.md` as generation input, and exposes `run_hunyuan_for_job(job_dir, config=None)` as a separate execution step that is not called during job creation.

**Tech Stack:** Python 3.12+, Pydantic, stdlib `urllib.request`/`urllib.error`, JSON job artifacts, pytest, ruff, mypy, existing FastAPI/React app.

---

## Global Constraints

- Do not import Hunyuan3D, torch, diffusers, CUDA, trimesh, or Blender dependencies.
- Do not add `requests`, `httpx`, or any new runtime dependency.
- Do not call Hunyuan during `WorkspaceManager.create_job()`.
- Do not run Blender or export final STL in this milestone.
- Do not read `prompt.md` for Hunyuan request content.
- Do not copy unknown `enhanced_prompt.json` keys into `hunyuan_request.json`.
- Keep all generated adapter artifacts inside the job folder.
- Preserve existing CAD and character prompt pipeline behavior.

---

## File Structure

- Create `src/agents/character/hunyuan/__init__.py`: public exports.
- Create `src/agents/character/hunyuan/config.py`: environment-backed `HunyuanConfig`.
- Create `src/agents/character/hunyuan/errors.py`: typed adapter exceptions.
- Create `src/agents/character/hunyuan/artifacts.py`: artifact models and read/write helpers.
- Create `src/agents/character/hunyuan/adapter.py`: adapter protocol, dry-run adapter, API-server adapter.
- Create `src/agents/character/hunyuan/runner.py`: job-folder execution helper and status/job metadata updates.
- Create `src/agents/character/hunyuan/manifest.json`: plugin metadata.
- Create `tests/backend/test_hunyuan_config.py`
- Create `tests/backend/test_hunyuan_artifacts.py`
- Create `tests/backend/test_hunyuan_adapter.py`
- Create `tests/backend/test_hunyuan_runner.py`

---

## Implementation Setup

- [ ] Create an isolated implementation branch or worktree from current `main` before Task 1:

```powershell
git worktree add .worktrees\hunyuan3d-adapter -b codex/hunyuan3d-adapter
cd .worktrees\hunyuan3d-adapter
```

- [ ] Run the backend baseline before editing:

```powershell
python -m pytest tests/backend/ -v
```

Expected: existing tests pass before Hunyuan adapter work starts.

---

### Task 1: Hunyuan Config And Errors

**Files:**
- Create: `src/agents/character/hunyuan/__init__.py`
- Create: `src/agents/character/hunyuan/config.py`
- Create: `src/agents/character/hunyuan/errors.py`
- Create: `tests/backend/test_hunyuan_config.py`

- [ ] **Step 1: Write failing config tests**

Create `tests/backend/test_hunyuan_config.py`:

```python
from src.agents.character.hunyuan.config import HunyuanConfig, load_hunyuan_config


def test_hunyuan_config_defaults_to_dry_run(monkeypatch) -> None:
    monkeypatch.delenv("STL_CREATOR_HUNYUAN_MODE", raising=False)
    monkeypatch.delenv("STL_CREATOR_HUNYUAN_API_URL", raising=False)

    config = load_hunyuan_config()

    assert config.mode == "dry_run"
    assert config.api_url == "http://127.0.0.1:8080"
    assert config.timeout_seconds == 600
    assert config.output_type == "glb"
    assert config.text_supported is False


def test_hunyuan_config_reads_environment(monkeypatch) -> None:
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_MODE", "api_server")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_API_URL", "http://localhost:9090")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_TIMEOUT_SECONDS", "30")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_OUTPUT_TYPE", "obj")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_TEXT_SUPPORTED", "true")

    config = load_hunyuan_config()

    assert config == HunyuanConfig(
        mode="api_server",
        api_url="http://localhost:9090",
        timeout_seconds=30,
        output_type="obj",
        text_supported=True,
    )
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_config.py -v
```

Expected: fail because `src.agents.character.hunyuan.config` does not exist.

- [ ] **Step 3: Implement config and errors**

Create `src/agents/character/hunyuan/config.py`:

```python
"""Configuration for local Hunyuan3D adapter execution."""

from __future__ import annotations

import os
from typing import Literal

from pydantic import BaseModel, Field

HunyuanMode = Literal["dry_run", "api_server", "disabled"]


class HunyuanConfig(BaseModel):
    mode: HunyuanMode = "dry_run"
    api_url: str = "http://127.0.0.1:8080"
    timeout_seconds: int = Field(default=600, ge=1)
    output_type: str = "glb"
    text_supported: bool = False


def load_hunyuan_config() -> HunyuanConfig:
    return HunyuanConfig(
        mode=_mode(os.getenv("STL_CREATOR_HUNYUAN_MODE", "dry_run")),
        api_url=os.getenv("STL_CREATOR_HUNYUAN_API_URL", "http://127.0.0.1:8080"),
        timeout_seconds=int(os.getenv("STL_CREATOR_HUNYUAN_TIMEOUT_SECONDS", "600")),
        output_type=os.getenv("STL_CREATOR_HUNYUAN_OUTPUT_TYPE", "glb").lstrip("."),
        text_supported=_bool(os.getenv("STL_CREATOR_HUNYUAN_TEXT_SUPPORTED", "false")),
    )


def _mode(value: str) -> HunyuanMode:
    normalized = value.strip().lower()
    if normalized in {"dry_run", "api_server", "disabled"}:
        return normalized  # type: ignore[return-value]
    return "dry_run"


def _bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}
```

Create `src/agents/character/hunyuan/errors.py`:

```python
"""Typed errors for local Hunyuan3D adapter execution."""

from __future__ import annotations


class HunyuanAdapterError(RuntimeError):
    """Base class for Hunyuan adapter failures."""


class MissingHunyuanPromptError(HunyuanAdapterError):
    """Raised when a job lacks artifacts/hunyuan_prompt.md."""


class UnsupportedPipelineError(HunyuanAdapterError):
    """Raised when the job is not an organic character pipeline job."""


class UnsupportedHunyuanInputError(HunyuanAdapterError):
    """Raised when the configured server cannot accept available inputs."""


class HunyuanServerError(HunyuanAdapterError):
    """Raised when the local Hunyuan server request fails."""


class HunyuanServerResponseError(HunyuanAdapterError):
    """Raised when the local Hunyuan server returns unsupported output."""
```

Create `src/agents/character/hunyuan/__init__.py`:

```python
"""Local Hunyuan3D adapter for organic character jobs."""
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_config.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/hunyuan/__init__.py src/agents/character/hunyuan/config.py src/agents/character/hunyuan/errors.py tests/backend/test_hunyuan_config.py
git commit -m "feat: add hunyuan adapter config"
```

---

### Task 2: Artifact Request Builder

**Files:**
- Create: `src/agents/character/hunyuan/artifacts.py`
- Create: `tests/backend/test_hunyuan_artifacts.py`

- [ ] **Step 1: Write failing artifact tests**

Create `tests/backend/test_hunyuan_artifacts.py`:

```python
import json
from pathlib import Path

import pytest

from src.agents.character.hunyuan.artifacts import (
    ENHANCED_PROMPT_ALLOWED_FIELDS,
    build_hunyuan_request,
    write_json_artifact,
)
from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import MissingHunyuanPromptError


def _job_dir(tmp_path: Path) -> Path:
    job_dir = tmp_path / "job_20260720_120000"
    artifacts = job_dir / "artifacts"
    artifacts.mkdir(parents=True)
    (job_dir / "prompt.md").write_text("# User Prompt\n\nRAW SECRET PROMPT\n", encoding="utf-8")
    (artifacts / "hunyuan_prompt.md").write_text(
        "# Hunyuan3D Character Prompt\n\nStructured printable doctor prompt.\n",
        encoding="utf-8",
    )
    (artifacts / "enhanced_prompt.json").write_text(
        json.dumps(
            {
                "role": "doctor",
                "styles": ["chibi"],
                "use_case": "mug_topper",
                "pose": "stable pose",
                "raw_prompt": "RAW SECRET PROMPT",
                "unexpected": "do not copy",
            }
        ),
        encoding="utf-8",
    )
    return job_dir


def test_build_hunyuan_request_reads_structured_artifacts_only(tmp_path: Path) -> None:
    job_dir = _job_dir(tmp_path)

    request = build_hunyuan_request(job_dir, HunyuanConfig())

    assert request.source_prompt_path == "artifacts/hunyuan_prompt.md"
    assert "Structured printable doctor prompt." in request.prompt
    assert "RAW SECRET PROMPT" not in request.model_dump_json()
    assert "unexpected" not in request.model_dump_json()
    assert set(request.enhanced_prompt).issubset(ENHANCED_PROMPT_ALLOWED_FIELDS)


def test_build_hunyuan_request_fails_when_prompt_artifact_missing(tmp_path: Path) -> None:
    job_dir = _job_dir(tmp_path)
    (job_dir / "artifacts" / "hunyuan_prompt.md").unlink()

    with pytest.raises(MissingHunyuanPromptError):
        build_hunyuan_request(job_dir, HunyuanConfig())


def test_write_json_artifact_writes_pretty_json(tmp_path: Path) -> None:
    target = tmp_path / "artifact.json"

    write_json_artifact(target, {"status": "ok"})

    assert json.loads(target.read_text(encoding="utf-8")) == {"status": "ok"}
    assert target.read_text(encoding="utf-8").endswith("\n")
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_artifacts.py -v
```

Expected: fail because `artifacts.py` does not exist.

- [ ] **Step 3: Implement artifact models and helpers**

Create `src/agents/character/hunyuan/artifacts.py`:

```python
"""Read and write Hunyuan adapter artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field

from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import MissingHunyuanPromptError

ENHANCED_PROMPT_ALLOWED_FIELDS = {
    "role",
    "role_modifiers",
    "styles",
    "use_case",
    "pose",
    "face_profile",
    "hair_profile",
    "clothing_profile",
    "accessories",
    "printability_constraints",
    "negative_constraints",
    "assumptions",
}


class HunyuanRequest(BaseModel):
    source_prompt_path: str = "artifacts/hunyuan_prompt.md"
    prompt: str
    output_type: str = "glb"
    seed: int = 1234
    num_inference_steps: int = 5
    guidance_scale: float = 5.0
    texture: bool = False
    enhanced_prompt: dict[str, object] = Field(default_factory=dict)


class HunyuanRunResult(BaseModel):
    mode: str
    status: str
    source_prompt_path: str = "artifacts/hunyuan_prompt.md"
    output_path: str | None = None
    content_type: str | None = None
    byte_length: int = 0
    duration_seconds: float = 0.0
    warnings: list[str] = Field(default_factory=list)


def build_hunyuan_request(job_dir: Path, config: HunyuanConfig) -> HunyuanRequest:
    prompt_path = job_dir / "artifacts" / "hunyuan_prompt.md"
    if not prompt_path.exists():
        raise MissingHunyuanPromptError("Missing artifacts/hunyuan_prompt.md")

    return HunyuanRequest(
        prompt=prompt_path.read_text(encoding="utf-8"),
        output_type=config.output_type,
        enhanced_prompt=_read_enhanced_prompt(job_dir),
    )


def write_json_artifact(path: Path, payload: BaseModel | dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(payload, BaseModel):
        content = payload.model_dump()
    else:
        content = payload
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _read_enhanced_prompt(job_dir: Path) -> dict[str, object]:
    path = job_dir / "artifacts" / "enhanced_prompt.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        key: value
        for key, value in data.items()
        if key in ENHANCED_PROMPT_ALLOWED_FIELDS
    }
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_artifacts.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/hunyuan/artifacts.py tests/backend/test_hunyuan_artifacts.py
git commit -m "feat: build hunyuan request artifacts"
```

---

### Task 3: Dry-Run Adapter

**Files:**
- Create: `src/agents/character/hunyuan/adapter.py`
- Create/Modify: `tests/backend/test_hunyuan_adapter.py`

- [ ] **Step 1: Write failing dry-run adapter tests**

Create `tests/backend/test_hunyuan_adapter.py`:

```python
from src.agents.character.hunyuan.adapter import DryRunHunyuanAdapter
from src.agents.character.hunyuan.artifacts import HunyuanRequest
from src.agents.character.hunyuan.config import HunyuanConfig


def test_dry_run_adapter_returns_success_without_mesh() -> None:
    adapter = DryRunHunyuanAdapter()
    request = HunyuanRequest(prompt="Structured prompt", output_type="glb")

    result, mesh = adapter.generate(request, HunyuanConfig())

    assert result.mode == "dry_run"
    assert result.status == "success"
    assert result.output_path is None
    assert mesh is None
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_adapter.py -v
```

Expected: fail because `adapter.py` does not exist.

- [ ] **Step 3: Implement adapter protocol and dry-run adapter**

Create `src/agents/character/hunyuan/adapter.py`:

```python
"""Hunyuan3D adapter implementations."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from src.agents.character.hunyuan.artifacts import HunyuanRequest, HunyuanRunResult
from src.agents.character.hunyuan.config import HunyuanConfig


class HunyuanAdapter(Protocol):
    def generate(
        self,
        request: HunyuanRequest,
        config: HunyuanConfig,
        reference_image: Path | None = None,
    ) -> tuple[HunyuanRunResult, bytes | None]:
        """Generate a raw mesh payload or return a non-mesh result."""


class DryRunHunyuanAdapter:
    def generate(
        self,
        request: HunyuanRequest,
        config: HunyuanConfig,
        reference_image: Path | None = None,
    ) -> tuple[HunyuanRunResult, bytes | None]:
        return (
            HunyuanRunResult(
                mode="dry_run",
                status="success",
                source_prompt_path=request.source_prompt_path,
                warnings=["Dry run only; no Hunyuan3D server was called."],
            ),
            None,
        )
```

- [ ] **Step 4: Run dry-run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_adapter.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/hunyuan/adapter.py tests/backend/test_hunyuan_adapter.py
git commit -m "feat: add hunyuan dry run adapter"
```

---

### Task 4: API-Server Adapter

**Files:**
- Modify: `src/agents/character/hunyuan/adapter.py`
- Modify: `tests/backend/test_hunyuan_adapter.py`

- [ ] **Step 1: Add failing API adapter tests**

Append to `tests/backend/test_hunyuan_adapter.py`:

```python
import base64
import json
from pathlib import Path
from urllib.error import HTTPError

import pytest

from src.agents.character.hunyuan.adapter import ApiServerHunyuanAdapter
from src.agents.character.hunyuan.errors import (
    HunyuanServerResponseError,
    UnsupportedHunyuanInputError,
)


class FakeResponse:
    def __init__(self, body: bytes, content_type: str = "application/octet-stream") -> None:
        self._body = body
        self.headers = {"Content-Type": content_type}

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None

    def read(self) -> bytes:
        return self._body


def test_api_adapter_posts_text_when_text_supported() -> None:
    calls = []

    def fake_urlopen(req, timeout):
        calls.append((req, timeout))
        return FakeResponse(b"mesh-bytes", "model/gltf-binary")

    adapter = ApiServerHunyuanAdapter(urlopen_func=fake_urlopen)
    request = HunyuanRequest(prompt="Structured prompt", output_type="glb")

    result, mesh = adapter.generate(
        request,
        HunyuanConfig(mode="api_server", text_supported=True, timeout_seconds=15),
    )

    body = json.loads(calls[0][0].data.decode("utf-8"))
    assert calls[0][0].full_url == "http://127.0.0.1:8080/generate"
    assert body["text"] == "Structured prompt"
    assert body["type"] == "glb"
    assert calls[0][1] == 15
    assert result.status == "success"
    assert result.content_type == "model/gltf-binary"
    assert mesh == b"mesh-bytes"


def test_api_adapter_uses_reference_image_before_text(tmp_path: Path) -> None:
    calls = []
    image = tmp_path / "reference.png"
    image.write_bytes(b"png-bytes")

    def fake_urlopen(req, timeout):
        calls.append(req)
        return FakeResponse(b"mesh-bytes")

    adapter = ApiServerHunyuanAdapter(urlopen_func=fake_urlopen)
    adapter.generate(
        HunyuanRequest(prompt="Structured prompt", output_type="glb"),
        HunyuanConfig(mode="api_server", text_supported=True),
        reference_image=image,
    )

    body = json.loads(calls[0].data.decode("utf-8"))
    assert body["image"] == base64.b64encode(b"png-bytes").decode("ascii")
    assert "text" not in body


def test_api_adapter_rejects_text_when_text_not_supported() -> None:
    adapter = ApiServerHunyuanAdapter(urlopen_func=lambda req, timeout: FakeResponse(b"mesh"))

    with pytest.raises(UnsupportedHunyuanInputError):
        adapter.generate(
            HunyuanRequest(prompt="Structured prompt"),
            HunyuanConfig(mode="api_server", text_supported=False),
        )


def test_api_adapter_accepts_json_model_base64() -> None:
    encoded = base64.b64encode(b"mesh-bytes").decode("ascii")
    adapter = ApiServerHunyuanAdapter(
        urlopen_func=lambda req, timeout: FakeResponse(
            json.dumps({"model_base64": encoded}).encode("utf-8"),
            "application/json",
        )
    )

    result, mesh = adapter.generate(
        HunyuanRequest(prompt="Structured prompt", output_type="glb"),
        HunyuanConfig(mode="api_server", text_supported=True),
    )

    assert result.content_type == "application/json"
    assert mesh == b"mesh-bytes"


def test_api_adapter_rejects_json_local_path_only() -> None:
    adapter = ApiServerHunyuanAdapter(
        urlopen_func=lambda req, timeout: FakeResponse(
            json.dumps({"path": "/tmp/model.glb"}).encode("utf-8"),
            "application/json",
        )
    )

    with pytest.raises(HunyuanServerResponseError):
        adapter.generate(
            HunyuanRequest(prompt="Structured prompt"),
            HunyuanConfig(mode="api_server", text_supported=True),
        )


def test_api_adapter_wraps_http_errors() -> None:
    def fake_urlopen(req, timeout):
        raise HTTPError(
            url=req.full_url,
            code=500,
            msg="server error",
            hdrs={},
            fp=None,
        )

    adapter = ApiServerHunyuanAdapter(urlopen_func=fake_urlopen)

    with pytest.raises(Exception, match="500"):
        adapter.generate(
            HunyuanRequest(prompt="Structured prompt"),
            HunyuanConfig(mode="api_server", text_supported=True),
        )
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_adapter.py -v
```

Expected: fail because `ApiServerHunyuanAdapter` is not implemented.

- [ ] **Step 3: Implement API-server adapter**

Update `src/agents/character/hunyuan/adapter.py` imports to add:

```python
import base64
import json
import time
from collections.abc import Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from src.agents.character.hunyuan.errors import (
    HunyuanServerError,
    HunyuanServerResponseError,
    UnsupportedHunyuanInputError,
)
```

Then append:

```python
UrlOpenFunc = Callable[[Request, int], object]

BINARY_CONTENT_TYPES = {
    "application/octet-stream",
    "model/gltf-binary",
    "application/zip",
}


class ApiServerHunyuanAdapter:
    def __init__(self, urlopen_func=urlopen) -> None:  # type: ignore[no-untyped-def]
        self._urlopen = urlopen_func

    def generate(
        self,
        request: HunyuanRequest,
        config: HunyuanConfig,
        reference_image: Path | None = None,
    ) -> tuple[HunyuanRunResult, bytes | None]:
        started = time.monotonic()
        body = _request_body(request, config, reference_image)
        http_request = Request(
            url=f"{config.api_url.rstrip('/')}/generate",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self._urlopen(http_request, timeout=config.timeout_seconds) as response:
                content_type = response.headers.get("Content-Type", "").split(";")[0]
                payload = response.read()
        except HTTPError as exc:
            raise HunyuanServerError(f"Hunyuan server returned HTTP {exc.code}") from exc
        except URLError as exc:
            raise HunyuanServerError(f"Hunyuan server request failed: {exc}") from exc

        mesh = _decode_response_payload(payload, content_type)
        return (
            HunyuanRunResult(
                mode="api_server",
                status="success",
                source_prompt_path=request.source_prompt_path,
                content_type=content_type,
                byte_length=len(mesh),
                duration_seconds=round(time.monotonic() - started, 3),
            ),
            mesh,
        )


def _request_body(
    request: HunyuanRequest,
    config: HunyuanConfig,
    reference_image: Path | None,
) -> dict[str, object]:
    body: dict[str, object] = {
        "type": request.output_type,
        "seed": request.seed,
        "num_inference_steps": request.num_inference_steps,
        "guidance_scale": request.guidance_scale,
        "texture": request.texture,
    }
    if reference_image is not None and reference_image.exists():
        body["image"] = base64.b64encode(reference_image.read_bytes()).decode("ascii")
        return body
    if config.text_supported:
        body["text"] = request.prompt
        return body
    raise UnsupportedHunyuanInputError(
        "Configured Hunyuan server requires image input or explicit text support."
    )


def _decode_response_payload(payload: bytes, content_type: str) -> bytes:
    if not payload:
        raise HunyuanServerResponseError("Hunyuan server returned an empty response.")
    if content_type in BINARY_CONTENT_TYPES:
        return payload
    if content_type == "application/json":
        data = json.loads(payload.decode("utf-8"))
        if "model_base64" not in data:
            raise HunyuanServerResponseError(
                "JSON Hunyuan response must include model_base64."
            )
        return base64.b64decode(data["model_base64"])
    raise HunyuanServerResponseError(
        f"Unsupported Hunyuan response content type: {content_type}"
    )
```

Then fix any mypy/ruff issues caused by `urlopen_func` typing by introducing a typed protocol or callable alias if needed.

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_adapter.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/hunyuan/adapter.py tests/backend/test_hunyuan_adapter.py
git commit -m "feat: add hunyuan api server adapter"
```

---

### Task 5: Job Runner And Metadata Updates

**Files:**
- Create: `src/agents/character/hunyuan/runner.py`
- Modify: `src/agents/character/hunyuan/__init__.py`
- Create: `tests/backend/test_hunyuan_runner.py`

- [ ] **Step 1: Write failing runner tests**

Create `tests/backend/test_hunyuan_runner.py`:

```python
import json
from pathlib import Path

import pytest

from backend.app.schemas.jobs import JobCreate
from backend.app.services.workspace import WorkspaceManager
from src.agents.character.hunyuan.adapter import DryRunHunyuanAdapter
from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import UnsupportedPipelineError
from src.agents.character.hunyuan.runner import run_hunyuan_for_job


def _make_character_job(tmp_jobs_root: Path, monkeypatch) -> Path:
    monkeypatch.setattr("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_jobs_root)
    job = WorkspaceManager().create_job(
        JobCreate(
            prompt="Cute chibi doctor graduation mug topper",
            additional_instructions="polymer clay style",
            engine_mode="auto",
            quality="balanced",
            preferred_ai="codex",
        )
    )
    return Path(job.job_folder)


def test_run_hunyuan_dry_run_writes_request_and_response(
    tmp_path: Path,
    monkeypatch,
) -> None:
    job_dir = _make_character_job(tmp_path / "jobs", monkeypatch)

    result = run_hunyuan_for_job(job_dir, HunyuanConfig(mode="dry_run"))

    assert result.status == "success"
    assert (job_dir / "artifacts" / "hunyuan_request.json").exists()
    assert (job_dir / "artifacts" / "hunyuan_response.json").exists()
    assert not (job_dir / "artifacts" / "hunyuan_raw_output.glb").exists()
    assert json.loads((job_dir / "status.json").read_text(encoding="utf-8")) == {
        "status": "pending"
    }


def test_run_hunyuan_disabled_is_skipped_without_failure(
    tmp_path: Path,
    monkeypatch,
) -> None:
    job_dir = _make_character_job(tmp_path / "jobs", monkeypatch)

    result = run_hunyuan_for_job(job_dir, HunyuanConfig(mode="disabled"))

    response = json.loads(
        (job_dir / "artifacts" / "hunyuan_response.json").read_text(encoding="utf-8")
    )
    assert result.status == "skipped"
    assert response["status"] == "skipped"
    assert json.loads((job_dir / "status.json").read_text(encoding="utf-8")) == {
        "status": "pending"
    }


class MeshAdapter:
    def generate(self, request, config, reference_image=None):
        from src.agents.character.hunyuan.artifacts import HunyuanRunResult

        return (
            HunyuanRunResult(
                mode="api_server",
                status="success",
                output_path="artifacts/hunyuan_raw_output.glb",
                content_type="model/gltf-binary",
                byte_length=10,
            ),
            b"mesh-bytes",
        )


def test_run_hunyuan_api_success_writes_mesh_and_job_metadata(
    tmp_path: Path,
    monkeypatch,
) -> None:
    job_dir = _make_character_job(tmp_path / "jobs", monkeypatch)

    result = run_hunyuan_for_job(
        job_dir,
        HunyuanConfig(mode="api_server", text_supported=True),
        adapter=MeshAdapter(),
    )

    job_data = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))
    assert result.output_path == "artifacts/hunyuan_raw_output.glb"
    assert (job_dir / "artifacts" / "hunyuan_raw_output.glb").read_bytes() == b"mesh-bytes"
    assert "artifacts/hunyuan_raw_output.glb" in job_data["generated_outputs"]
    assert job_data["metadata"]["hunyuan"]["mesh_artifact"] == "artifacts/hunyuan_raw_output.glb"
    assert (
        job_data["metadata"]["next_step_inputs"]["blender_cleanup_mesh"]
        == "artifacts/hunyuan_raw_output.glb"
    )
    assert json.loads((job_dir / "status.json").read_text(encoding="utf-8")) == {
        "status": "pending"
    }


def test_run_hunyuan_rejects_non_character_job(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("backend.app.services.workspace.DEFAULT_JOBS_ROOT", tmp_path / "jobs")
    job = WorkspaceManager().create_job(
        JobCreate(prompt="Phone stand", engine_mode="auto", quality="balanced")
    )

    with pytest.raises(UnsupportedPipelineError):
        run_hunyuan_for_job(Path(job.job_folder), HunyuanConfig(mode="dry_run"))


class FailingAdapter(DryRunHunyuanAdapter):
    def generate(self, request, config, reference_image=None):
        raise RuntimeError("boom")


def test_run_hunyuan_failure_writes_error_and_failed_status(
    tmp_path: Path,
    monkeypatch,
) -> None:
    job_dir = _make_character_job(tmp_path / "jobs", monkeypatch)

    with pytest.raises(RuntimeError):
        run_hunyuan_for_job(job_dir, HunyuanConfig(mode="dry_run"), adapter=FailingAdapter())

    assert json.loads((job_dir / "status.json").read_text(encoding="utf-8")) == {
        "status": "failed"
    }
    error = json.loads((job_dir / "artifacts" / "hunyuan_error.json").read_text(encoding="utf-8"))
    assert error["error_type"] == "RuntimeError"
    assert error["message"] == "boom"
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_runner.py -v
```

Expected: fail because `runner.py` does not exist.

- [ ] **Step 3: Implement runner**

Create `src/agents/character/hunyuan/runner.py`:

```python
"""Execute the Hunyuan adapter step for existing organic character jobs."""

from __future__ import annotations

import json
from pathlib import Path

from src.agents.character.hunyuan.adapter import (
    ApiServerHunyuanAdapter,
    DryRunHunyuanAdapter,
    HunyuanAdapter,
)
from src.agents.character.hunyuan.artifacts import (
    HunyuanRunResult,
    build_hunyuan_request,
    write_json_artifact,
)
from src.agents.character.hunyuan.config import HunyuanConfig, load_hunyuan_config
from src.agents.character.hunyuan.errors import UnsupportedPipelineError


def run_hunyuan_for_job(
    job_dir: Path,
    config: HunyuanConfig | None = None,
    adapter: HunyuanAdapter | None = None,
) -> HunyuanRunResult:
    resolved_config = config or load_hunyuan_config()
    _assert_character_job(job_dir)
    previous_status = _read_status(job_dir)
    request = build_hunyuan_request(job_dir, resolved_config)
    write_json_artifact(job_dir / "artifacts" / "hunyuan_request.json", request)

    if resolved_config.mode == "disabled":
        result = HunyuanRunResult(
            mode="disabled",
            status="skipped",
            source_prompt_path=request.source_prompt_path,
            warnings=["Hunyuan adapter disabled by configuration."],
        )
        write_json_artifact(job_dir / "artifacts" / "hunyuan_response.json", result)
        _write_status(job_dir, previous_status)
        return result

    selected_adapter = adapter or _adapter_for_config(resolved_config)
    _write_status(job_dir, "running")
    try:
        result, mesh = selected_adapter.generate(
            request,
            resolved_config,
            reference_image=_reference_image(job_dir),
        )
        if mesh is not None:
            output_path = f"artifacts/hunyuan_raw_output.{resolved_config.output_type}"
            (job_dir / output_path).write_bytes(mesh)
            result.output_path = output_path
            result.byte_length = len(mesh)
            _update_job_metadata(job_dir, output_path)
        write_json_artifact(job_dir / "artifacts" / "hunyuan_response.json", result)
        _write_status(job_dir, previous_status)
        return result
    except Exception as exc:
        write_json_artifact(
            job_dir / "artifacts" / "hunyuan_error.json",
            {"error_type": type(exc).__name__, "message": str(exc)},
        )
        _write_status(job_dir, "failed")
        raise


def _adapter_for_config(config: HunyuanConfig) -> HunyuanAdapter:
    if config.mode == "api_server":
        return ApiServerHunyuanAdapter()
    return DryRunHunyuanAdapter()


def _assert_character_job(job_dir: Path) -> None:
    data = _read_job_json(job_dir)
    pipeline = data.get("pipeline_plan", {}).get("pipeline")
    if pipeline != "organic_character":
        raise UnsupportedPipelineError("Hunyuan adapter only supports organic character jobs.")


def _read_job_json(job_dir: Path) -> dict[str, object]:
    return json.loads((job_dir / "job.json").read_text(encoding="utf-8"))


def _write_job_json(job_dir: Path, data: dict[str, object]) -> None:
    (job_dir / "job.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def _read_status(job_dir: Path) -> str:
    path = job_dir / "status.json"
    if not path.exists():
        return "pending"
    return str(json.loads(path.read_text(encoding="utf-8")).get("status", "pending"))


def _write_status(job_dir: Path, status: str) -> None:
    write_json_artifact(job_dir / "status.json", {"status": status})


def _reference_image(job_dir: Path) -> Path | None:
    path = job_dir / "input" / "reference.png"
    return path if path.exists() else None


def _update_job_metadata(job_dir: Path, output_path: str) -> None:
    data = _read_job_json(job_dir)
    generated = data.setdefault("generated_outputs", [])
    if isinstance(generated, list) and output_path not in generated:
        generated.append(output_path)
    metadata = data.setdefault("metadata", {})
    if not isinstance(metadata, dict):
        metadata = {}
        data["metadata"] = metadata
    metadata["hunyuan"] = {"mesh_artifact": output_path}
    metadata["next_step_inputs"] = {"blender_cleanup_mesh": output_path}
    _write_job_json(job_dir, data)
```

Update `src/agents/character/hunyuan/__init__.py`:

```python
"""Local Hunyuan3D adapter for organic character jobs."""

from src.agents.character.hunyuan.runner import run_hunyuan_for_job

__all__ = ["run_hunyuan_for_job"]
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_hunyuan_runner.py -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/hunyuan/runner.py src/agents/character/hunyuan/__init__.py tests/backend/test_hunyuan_runner.py
git commit -m "feat: run hunyuan for character jobs"
```

---

### Task 6: Manifest And Integration Regression

**Files:**
- Create: `src/agents/character/hunyuan/manifest.json`
- Modify: `tests/backend/test_hunyuan_runner.py`
- Modify: `tests/backend/test_character_assets.py`

- [ ] **Step 1: Add failing manifest and regression tests**

Append to `tests/backend/test_character_assets.py`:

```python

def test_hunyuan_adapter_manifest_exists() -> None:
    manifest = BASE_DIR / "src" / "agents" / "character" / "hunyuan" / "manifest.json"
    assert manifest.exists()
```

Append to `tests/backend/test_hunyuan_runner.py`:

```python

def test_run_hunyuan_does_not_change_workspace_creation_contract(
    tmp_path: Path,
    monkeypatch,
) -> None:
    job_dir = _make_character_job(tmp_path / "jobs", monkeypatch)

    assert (job_dir / "artifacts" / "hunyuan_prompt.md").exists()
    assert not (job_dir / "artifacts" / "hunyuan_request.json").exists()
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m pytest tests/backend/test_character_assets.py::test_hunyuan_adapter_manifest_exists tests/backend/test_hunyuan_runner.py::test_run_hunyuan_does_not_change_workspace_creation_contract -v
```

Expected: manifest test fails because manifest does not exist; workspace contract test should pass.

- [ ] **Step 3: Add manifest**

Create `src/agents/character/hunyuan/manifest.json`:

```json
{
  "id": "character_hunyuan_adapter",
  "name": "Hunyuan3D Character Adapter",
  "pipeline": "organic_character",
  "modes": ["dry_run", "api_server", "disabled"],
  "entrypoint": "src.agents.character.hunyuan.runner:run_hunyuan_for_job",
  "source_artifacts": [
    "artifacts/enhanced_prompt.json",
    "artifacts/hunyuan_prompt.md"
  ],
  "output_artifacts": [
    "artifacts/hunyuan_request.json",
    "artifacts/hunyuan_response.json",
    "artifacts/hunyuan_error.json",
    "artifacts/hunyuan_raw_output.<type>"
  ],
  "raw_prompt_allowed": false
}
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
python -m pytest tests/backend/test_character_assets.py::test_hunyuan_adapter_manifest_exists tests/backend/test_hunyuan_runner.py::test_run_hunyuan_does_not_change_workspace_creation_contract -v
```

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/agents/character/hunyuan/manifest.json tests/backend/test_character_assets.py tests/backend/test_hunyuan_runner.py
git commit -m "feat: add hunyuan adapter manifest"
```

---

### Task 7: Full Verification

**Files:**
- No new files expected.

- [ ] **Step 1: Run full backend tests**

Run:

```powershell
python -m pytest tests/backend/ -v
```

Expected: all tests pass.

- [ ] **Step 2: Run ruff**

Run:

```powershell
ruff check backend/ tests/ src/
```

Expected: all checks pass.

- [ ] **Step 3: Run mypy**

Run:

```powershell
mypy backend/ src/ --explicit-package-bases
```

Expected: no issues found.

- [ ] **Step 4: Run frontend TypeScript**

Run:

```powershell
cd frontend
npx tsc --noEmit
```

Expected: exit code 0.

- [ ] **Step 5: Inspect final diff**

Run:

```powershell
git status --short --branch
git diff --stat
git diff --check
```

Expected: only Hunyuan adapter source, tests, and manifest changes are present; no whitespace errors.

- [ ] **Step 6: Final commit if needed**

If verification caused any test-only cleanup changes:

```powershell
git add <changed-files>
git commit -m "test: verify hunyuan adapter integration"
```

Skip this commit if there are no changes.

---

## Final Integration

- [ ] Push branch:

```powershell
git push -u origin codex/hunyuan3d-adapter
```

- [ ] Open a draft PR titled `Add Hunyuan3D adapter MVP`.

## Plan Review Notes

- The plan intentionally keeps Hunyuan execution out of job creation.
- The plan uses stdlib HTTP to avoid adding runtime dependencies.
- The plan includes no Hunyuan model import, no GPU process management, no Blender cleanup, and no STL export.
- API-server mode is testable with fake `urlopen` callables and does not require a real Hunyuan server.
- Final STL generation remains a separate Blender cleanup/export milestone.
