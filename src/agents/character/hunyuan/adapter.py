"""Hunyuan3D adapter implementations."""

from __future__ import annotations

import base64
import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Protocol, cast
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from src.agents.character.hunyuan.artifacts import HunyuanRequest, HunyuanRunResult
from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import (
    HunyuanServerError,
    HunyuanServerResponseError,
    UnsupportedHunyuanInputError,
)

BINARY_CONTENT_TYPES = {
    "application/octet-stream",
    "model/gltf-binary",
    "application/zip",
}


class HeaderMap(Protocol):
    def get(self, name: str, default: str = "") -> str:
        """Return a header value."""


class ResponseLike(Protocol):
    headers: HeaderMap

    def __enter__(self) -> ResponseLike:
        """Enter response context."""

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        """Exit response context."""

    def read(self) -> bytes:
        """Read response bytes."""


UrlOpenFunc = Callable[[Request, int], ResponseLike]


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
        _ = (config, reference_image)
        return (
            HunyuanRunResult(
                mode="dry_run",
                status="success",
                source_prompt_path=request.source_prompt_path,
                warnings=["Dry run only; no Hunyuan3D server was called."],
            ),
            None,
        )


class ApiServerHunyuanAdapter:
    def __init__(self, urlopen_func: UrlOpenFunc | None = None) -> None:
        self._urlopen = urlopen_func or cast(UrlOpenFunc, urlopen)

    def generate(
        self,
        request: HunyuanRequest,
        config: HunyuanConfig,
        reference_image: Path | None = None,
    ) -> tuple[HunyuanRunResult, bytes | None]:
        started = time.monotonic()
        body = _request_body(request, config, reference_image)
        http_request = Request(  # noqa: S310
            url=_api_endpoint(config),
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self._urlopen(http_request, config.timeout_seconds) as response:
                content_type = _content_type(response.headers)
                payload = response.read()
        except HTTPError as exc:
            raise HunyuanServerError(f"Hunyuan server returned HTTP {exc.code}") from exc
        except URLError as exc:
            raise HunyuanServerError(f"Hunyuan server request failed: {exc}") from exc

        mesh = _decode_response_payload(payload, content_type)
        return (
            HunyuanRunResult(
                mode="hf_space_remote",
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


def _api_endpoint(config: HunyuanConfig) -> str:
    endpoint = f"{config.api_url.rstrip('/')}/generate"
    parsed = urlparse(endpoint)
    if parsed.scheme not in {"http", "https"}:
        raise HunyuanServerError("Hunyuan server URL must use http or https.")
    return endpoint


def _content_type(headers: HeaderMap) -> str:
    return headers.get("Content-Type", "").split(";")[0]
