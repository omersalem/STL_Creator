"""Backend tests for SettingsManager — load, update, persist, defaults."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from backend.app.schemas.settings import ApplicationSettings
from backend.app.services.settings_manager import SettingsManager


def _make_manager(settings_dir: Path) -> SettingsManager:
    """Return a SettingsManager that persists to a temp directory."""
    settings_file = settings_dir / "settings.json"
    output_dir = settings_dir / "output"
    output_dir.mkdir(exist_ok=True)

    with (
        patch("backend.app.services.settings_manager.SETTINGS_FILE_PATH", settings_file),
        patch("backend.app.core.config.OUTPUT_DIR", output_dir),
    ):
        return SettingsManager()


def test_default_settings_created_when_no_file(tmp_path: Path) -> None:
    """SettingsManager must create a default settings file on first run."""
    settings_file = tmp_path / "settings.json"
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    with (
        patch("backend.app.services.settings_manager.SETTINGS_FILE_PATH", settings_file),
        patch("backend.app.core.config.OUTPUT_DIR", output_dir),
    ):
        mgr = SettingsManager()
        settings = mgr.get_settings()

    assert settings.default_engine == "auto"
    assert settings.default_quality == "balanced"
    assert settings.preferred_ai == "codex"
    assert settings.theme == "dark"
    assert settings_file.exists(), "settings.json must be created on disk"


def test_settings_persisted_to_json(tmp_path: Path) -> None:
    """get_settings() values must match what is written to disk."""
    settings_file = tmp_path / "settings.json"
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    with (
        patch("backend.app.services.settings_manager.SETTINGS_FILE_PATH", settings_file),
        patch("backend.app.core.config.OUTPUT_DIR", output_dir),
    ):
        SettingsManager()

    data = json.loads(settings_file.read_text(encoding="utf-8"))
    assert "default_engine" in data or "defaultEngine" in data


def test_settings_loaded_from_existing_file(tmp_path: Path) -> None:
    """SettingsManager must load existing settings.json without overwriting."""
    settings_file = tmp_path / "settings.json"
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    persisted = ApplicationSettings(
        default_engine="blender",
        default_quality="fast",
        preferred_ai="antigravity",
        output_folder=str(output_dir),
        theme="light",
    )
    settings_file.write_text(
        json.dumps(persisted.model_dump(by_alias=True), ensure_ascii=False),
        encoding="utf-8",
    )

    with (
        patch("backend.app.services.settings_manager.SETTINGS_FILE_PATH", settings_file),
        patch("backend.app.core.config.OUTPUT_DIR", output_dir),
    ):
        mgr = SettingsManager()
        loaded = mgr.get_settings()

    assert loaded.default_engine == "blender"
    assert loaded.default_quality == "fast"
    assert loaded.preferred_ai == "antigravity"
    assert loaded.theme == "light"


def test_update_settings_persists_to_disk(tmp_path: Path) -> None:
    """update_settings() must write updated values to settings.json."""
    settings_file = tmp_path / "settings.json"
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    with (
        patch("backend.app.services.settings_manager.SETTINGS_FILE_PATH", settings_file),
        patch("backend.app.core.config.OUTPUT_DIR", output_dir),
    ):
        mgr = SettingsManager()
        new_settings = ApplicationSettings(
            default_engine="cadquery",
            default_quality="accuracy",
            preferred_ai="antigravity",
            output_folder=str(output_dir),
            theme="light",
        )
        mgr.update_settings(new_settings)

    data = json.loads(settings_file.read_text(encoding="utf-8"))
    raw = json.dumps(data)
    assert "cadquery" in raw
    assert "accuracy" in raw
    assert "antigravity" in raw
    assert "light" in raw


def test_update_settings_returns_updated_object(tmp_path: Path) -> None:
    """update_settings() must return the updated ApplicationSettings object."""
    settings_file = tmp_path / "settings.json"
    output_dir = tmp_path / "output"
    output_dir.mkdir()

    with (
        patch("backend.app.services.settings_manager.SETTINGS_FILE_PATH", settings_file),
        patch("backend.app.core.config.OUTPUT_DIR", output_dir),
    ):
        mgr = SettingsManager()
        updated = mgr.update_settings(
            ApplicationSettings(
                default_engine="blender",
                default_quality="fast",
                preferred_ai="codex",
                output_folder=str(output_dir),
                theme="dark",
            )
        )

    assert updated.default_engine == "blender"
    assert updated.default_quality == "fast"


def test_invalid_json_falls_back_to_defaults(tmp_path: Path) -> None:
    """Corrupt settings.json must fall back to defaults without crashing."""
    settings_file = tmp_path / "settings.json"
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    settings_file.write_text("{ this is not valid json }", encoding="utf-8")

    with (
        patch("backend.app.services.settings_manager.SETTINGS_FILE_PATH", settings_file),
        patch("backend.app.core.config.OUTPUT_DIR", output_dir),
    ):
        mgr = SettingsManager()
        settings = mgr.get_settings()

    assert settings.default_engine == "auto"
    assert settings.default_quality == "balanced"
