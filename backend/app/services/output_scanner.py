"""OutputScanner — scans all job output/ folders for generated files.

Used by the "Generated Files" page in the frontend.
No database. Reads directly from the filesystem.
"""

from __future__ import annotations

import re

from loguru import logger

from backend.app.core.config import BASE_DIR
from backend.app.schemas.jobs import OutputFile

DEFAULT_JOBS_ROOT = BASE_DIR / "jobs"


class OutputScanner:
    """Scans all jobs/*/output/ directories for final generated files."""

    def scan_all(self) -> list[OutputFile]:
        """Return all output files across every job, newest job first."""
        jobs_root = DEFAULT_JOBS_ROOT
        if not jobs_root.exists():
            return []

        results: list[OutputFile] = []

        for job_dir in sorted(jobs_root.iterdir(), reverse=True):
            if not job_dir.is_dir() or not re.match(r"^job_\d{8}_\d{6}$", job_dir.name):
                continue
            output_dir = job_dir / "output"
            if not output_dir.exists():
                continue
            for f in sorted(output_dir.iterdir()):
                if f.is_file() and not f.name.startswith("."):
                    try:
                        results.append(
                            OutputFile(
                                name=f.name,
                                path=str(f.resolve()),
                                size_bytes=f.stat().st_size,
                                extension=f.suffix.lstrip(".").lower(),
                                is_final=True,
                            )
                        )
                    except Exception as e:
                        logger.warning(f"Failed to stat file {f}: {e}")

        logger.debug(f"OutputScanner found {len(results)} generated files.")
        return results


# Singleton
output_scanner = OutputScanner()
