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
