"""Hunyuan3D Local Runtime Service Orchestrator & Boot Manager.

Handles service health check polling, automatic local service startup, wait retries,
and structured event logging.
"""

from __future__ import annotations

import os
import subprocess
import time
import urllib.error
import urllib.request
from typing import Any

from loguru import logger


class HunyuanStartupManager:
    """Manages boot sequence, health checks, retries, and startup for Hunyuan3D local service."""

    def __init__(
        self,
        api_base_url: str = "http://127.0.0.1:8000",
        health_endpoint: str = "/health",
        startup_command: str = "start_hunyuan3d.bat",
        working_directory: str = "",
        executable_path: str = "",
        startup_timeout_seconds: int = 60,
        retry_interval_seconds: float = 2.0,
        auto_start_service: bool = True,
    ) -> None:
        self.api_base_url = api_base_url.rstrip("/")
        self.health_endpoint = health_endpoint.lstrip("/")
        self.startup_command = startup_command
        self.working_directory = working_directory
        self.executable_path = executable_path
        self.startup_timeout_seconds = startup_timeout_seconds
        self.retry_interval_seconds = retry_interval_seconds
        self.auto_start_service = auto_start_service
        self._process: subprocess.Popen[bytes] | None = None

    @property
    def health_url(self) -> str:
        return f"{self.api_base_url}/{self.health_endpoint}"

    def check_health(self) -> bool:
        """Poll the configured health endpoint via HTTP GET."""
        try:
            req = urllib.request.Request(
                self.health_url,
                headers={"User-Agent": "AI-STL-Studio-Orchestrator/1.0"},
            )
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                return resp.status == 200
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    def start_service(self) -> subprocess.Popen[bytes] | None:
        """Execute the configured local startup command."""
        if not self.startup_command.strip():
            logger.warning("No Hunyuan3D startup command configured.")
            return None

        cwd = self.working_directory if self.working_directory and os.path.exists(self.working_directory) else None
        logger.info(f"Orchestrator executing Hunyuan3D startup command: '{self.startup_command}' (cwd: {cwd})")

        try:
            # On Windows, execute via shell/cmd if needed
            self._process = subprocess.Popen(
                self.startup_command,
                shell=True,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            return self._process
        except Exception as exc:
            logger.error(f"Failed to execute Hunyuan3D startup command '{self.startup_command}': {exc}")
            return None

    def ensure_service_running(self) -> dict[str, Any]:
        """Perform the complete boot sequence:
        1. Check if API is reachable. If reachable -> return success immediately.
        2. If unreachable & auto_start_service enabled -> execute startup command.
        3. Poll health check every `retry_interval_seconds` up to `startup_timeout_seconds`.
        4. If still unreachable after timeout -> return failure status with explicit user options.
        """
        logger.info(f"Orchestrator checking Hunyuan3D health at: {self.health_url}")
        
        start_time = time.time()

        # Step 1: Check initial health
        if self.check_health():
            logger.info("Hunyuan3D API is reachable and healthy. Continuing generation.")
            return {
                "status": "already_running",
                "healthy": True,
                "api_url": self.api_base_url,
                "duration_seconds": round(time.time() - start_time, 2),
                "retry_count": 0,
            }

        # Step 2: Attempt local startup if not reachable
        if not self.auto_start_service:
            logger.warning("Hunyuan3D API unreachable and auto_start_service is disabled.")
            return self._build_failure_result("Service unreachable and auto-start disabled.", 0, time.time() - start_time)

        logger.info("Hunyuan3D API unreachable. Initiating local service startup procedure...")
        self.start_service()

        # Step 3: Poll health endpoint retry loop
        retries = 0
        while time.time() - start_time < self.startup_timeout_seconds:
            retries += 1
            time.sleep(self.retry_interval_seconds)
            
            elapsed = round(time.time() - start_time, 2)
            if self.check_health():
                logger.info(f"Hunyuan3D API became ready after {elapsed}s ({retries} retries).")
                return {
                    "status": "started_successfully",
                    "healthy": True,
                    "api_url": self.api_base_url,
                    "duration_seconds": elapsed,
                    "retry_count": retries,
                    "startup_command": self.startup_command,
                }
            logger.debug(f"Health check retry #{retries} failed ({elapsed}s / {self.startup_timeout_seconds}s timeout)...")

        elapsed = round(time.time() - start_time, 2)
        logger.error(f"Hunyuan3D service startup timed out after {elapsed}s ({retries} retries). API remains unreachable.")
        return self._build_failure_result("Hunyuan3D API unreachable after startup command and timeout polling.", retries, elapsed)

    def _build_failure_result(self, reason: str, retries: int, elapsed: float) -> dict[str, Any]:
        return {
            "status": "failed_timeout",
            "healthy": False,
            "api_url": self.api_base_url,
            "reason": reason,
            "duration_seconds": elapsed,
            "retry_count": retries,
            "startup_command": self.startup_command,
            "user_options": [
                "Retry Startup",
                "Open Hunyuan3D Logs",
                "Open Configuration",
                "Use Blender Instead",
                "Cancel Job",
            ],
            "automatic_fallback_disallowed": True,
        }
