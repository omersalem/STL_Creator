import base64
import json
from pathlib import Path
from urllib.error import HTTPError

import pytest

from src.agents.character.hunyuan.adapter import ApiServerHunyuanAdapter, DryRunHunyuanAdapter
from src.agents.character.hunyuan.artifacts import HunyuanRequest
from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import (
    HunyuanServerError,
    HunyuanServerResponseError,
    UnsupportedHunyuanInputError,
)

# Convenience: a config that points at a local stub URL so the adapter can
# build valid HTTP requests without reaching the real HF Space.
_STUB_URL = "http://127.0.0.1:8080"


def _hf_config(**kwargs) -> HunyuanConfig:
    """Return an hf_space_remote config pointing at the local stub."""
    return HunyuanConfig(mode="hf_space_remote", api_url=_STUB_URL, **kwargs)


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


def test_dry_run_adapter_returns_success_without_mesh() -> None:
    adapter = DryRunHunyuanAdapter()
    request = HunyuanRequest(prompt="Structured prompt", output_type="glb")

    result, mesh = adapter.generate(request, HunyuanConfig())

    assert result.mode == "dry_run"
    assert result.status == "success"
    assert result.output_path is None
    assert mesh is None


def test_api_adapter_posts_text_when_text_supported() -> None:
    calls = []

    def fake_urlopen(req, timeout):
        calls.append((req, timeout))
        return FakeResponse(b"mesh-bytes", "model/gltf-binary")

    adapter = ApiServerHunyuanAdapter(urlopen_func=fake_urlopen)
    request = HunyuanRequest(prompt="Structured prompt", output_type="glb")

    result, mesh = adapter.generate(
        request,
        _hf_config(text_supported=True, timeout_seconds=15),
    )

    body = json.loads(calls[0][0].data.decode("utf-8"))
    assert calls[0][0].full_url == f"{_STUB_URL}/generate"
    assert body["text"] == "Structured prompt"
    assert body["type"] == "glb"
    assert calls[0][1] == 15
    assert result.status == "success"
    assert result.mode == "hf_space_remote"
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
        _hf_config(text_supported=True),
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
            _hf_config(text_supported=False),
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
        _hf_config(text_supported=True),
    )

    assert result.content_type == "application/json"
    assert mesh == b"mesh-bytes"


def test_api_adapter_rejects_json_local_path_only() -> None:
    adapter = ApiServerHunyuanAdapter(
        urlopen_func=lambda req, timeout: FakeResponse(
            json.dumps({"path": "server/model.glb"}).encode("utf-8"),
            "application/json",
        )
    )

    with pytest.raises(HunyuanServerResponseError):
        adapter.generate(
            HunyuanRequest(prompt="Structured prompt"),
            _hf_config(text_supported=True),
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

    with pytest.raises(HunyuanServerError, match="500"):
        adapter.generate(
            HunyuanRequest(prompt="Structured prompt"),
            _hf_config(text_supported=True),
        )
