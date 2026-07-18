from pathlib import Path

# Project root — one level above the backend/ package
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent

# Backend directory
BACKEND_DIR = BASE_DIR / "backend"

# Application-level directories (inside backend/app/)
APP_DIR = BACKEND_DIR / "app"
SETTINGS_DIR = APP_DIR / "settings"
LOGS_DIR = APP_DIR / "logs"
STATIC_DIR = APP_DIR / "static"

# Project-root-level directories
JOBS_DIR = BASE_DIR / "jobs"
OUTPUT_DIR = BASE_DIR / "output"
HISTORY_DIR = BASE_DIR / "history"
ASSETS_DIR = BASE_DIR / "assets"

# Settings file path
SETTINGS_FILE_PATH = SETTINGS_DIR / "settings.json"

# Ensure core directories exist on import
for _directory in [SETTINGS_DIR, LOGS_DIR, STATIC_DIR, JOBS_DIR, OUTPUT_DIR]:
    _directory.mkdir(parents=True, exist_ok=True)

# Default server config
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
