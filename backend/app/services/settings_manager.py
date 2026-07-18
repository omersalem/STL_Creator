import json
from pathlib import Path

from loguru import logger

from backend.app.core.config import OUTPUT_DIR, SETTINGS_FILE_PATH
from backend.app.schemas.settings import ApplicationSettings


class SettingsManager:
    """Manages application-wide settings with JSON persistence."""

    def __init__(self) -> None:
        self._settings: ApplicationSettings = self._load_settings()

    def _load_settings(self) -> ApplicationSettings:
        """Loads settings from local JSON file or builds default settings."""
        if SETTINGS_FILE_PATH.exists():
            try:
                with SETTINGS_FILE_PATH.open(encoding="utf-8") as f:
                    data = json.load(f)
                    logger.info("Application settings loaded successfully from disk.")
                    return ApplicationSettings.model_validate(data)
            except Exception as e:
                logger.error(f"Failed to parse settings JSON. Reverting to defaults. Error: {e}")

        # Default settings if file does not exist or fails to load
        default_settings = ApplicationSettings(
            default_engine="auto",
            default_quality="balanced",
            preferred_ai="codex",
            output_folder=str(OUTPUT_DIR.resolve()),
            theme="dark",
        )
        self._save_to_disk(default_settings)
        return default_settings


    def _save_to_disk(self, settings: ApplicationSettings) -> None:
        """Writes current settings object to storage file atomically."""
        try:
            SETTINGS_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
            temp_file = SETTINGS_FILE_PATH.with_suffix(".tmp")
            with temp_file.open("w", encoding="utf-8") as f:
                json.dump(settings.model_dump(by_alias=True), f, indent=4, ensure_ascii=False)
            temp_file.replace(SETTINGS_FILE_PATH)
            logger.info("Application settings persisted atomically to disk.")
        except Exception as e:
            logger.error(f"Failed to write settings to disk: {e}")

    def get_settings(self) -> ApplicationSettings:
        """Retrieves active application settings."""
        return self._settings

    def update_settings(self, new_settings: ApplicationSettings) -> ApplicationSettings:
        """Overwrites existing configuration and saves to local disk."""
        self._settings = new_settings
        self._save_to_disk(new_settings)

        # Ensure output folder exists if path changed
        try:
            Path(new_settings.output_folder).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            msg = f"Could not create output folder '{new_settings.output_folder}': {e}"
            logger.warning(msg)

        return self._settings


# Global singleton settings manager
settings_manager = SettingsManager()
