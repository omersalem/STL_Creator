"""Pytest configuration for backend/generator integration tests."""

import sys
from pathlib import Path

import pytest

# Ensure the project root (containing backend/) is on sys.path
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


@pytest.fixture
def anyio_backend() -> str:
    """Configures the anyio backend for async tests."""
    return "asyncio"
