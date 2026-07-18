import sys
from pathlib import Path

import uvicorn

# Add project root to path to ensure backend package can be imported
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from backend.app.core.config import DEFAULT_HOST, DEFAULT_PORT  # noqa: E402

if __name__ == "__main__":
    print(f"Starting AI STL Studio Backend on http://{DEFAULT_HOST}:{DEFAULT_PORT}...")
    uvicorn.run(
        "backend.app.main:app",
        host=DEFAULT_HOST,
        port=DEFAULT_PORT,
        reload=True,
        reload_dirs=[str(Path(__file__).resolve().parent / "app")],
    )
