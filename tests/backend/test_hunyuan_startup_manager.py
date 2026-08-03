import subprocess
from unittest.mock import MagicMock, patch

from src.agents.character.hunyuan.startup import HunyuanStartupManager


def test_hunyuan_startup_manager_health_check_success() -> None:
    mgr = HunyuanStartupManager(api_base_url="http://127.0.0.1:8000", health_endpoint="/health")

    mock_resp = MagicMock()
    mock_resp.status = 200
    mock_cm = MagicMock()
    mock_cm.__enter__.return_value = mock_resp

    with patch("urllib.request.urlopen", return_value=mock_cm):
        assert mgr.check_health() is True


def test_hunyuan_startup_manager_health_check_unreachable() -> None:
    mgr = HunyuanStartupManager(api_base_url="http://127.0.0.1:8000", health_endpoint="/health")

    with patch("urllib.request.urlopen", side_effect=OSError("Connection refused")):
        assert mgr.check_health() is False


def test_hunyuan_startup_manager_auto_start_and_retry_polling() -> None:
    mgr = HunyuanStartupManager(
        api_base_url="http://127.0.0.1:8000",
        health_endpoint="/health",
        startup_command="echo starting...",
        startup_timeout_seconds=5,
        retry_interval_seconds=0.1,
        auto_start_service=True,
    )

    # Health check sequence: [False (unreachable), False (starting...), True (ready!)]
    health_sequence = [False, False, True]

    def mock_check_health() -> bool:
        if health_sequence:
            return health_sequence.pop(0)
        return True

    with patch.object(mgr, "check_health", side_effect=mock_check_health), \
         patch.object(mgr, "start_service") as mock_start:
        result = mgr.ensure_service_running()

        assert result["status"] == "started_successfully"
        assert result["healthy"] is True
        assert result["retry_count"] >= 1
        assert mock_start.called


def test_hunyuan_startup_manager_timeout_disallows_automatic_blender_fallback() -> None:
    mgr = HunyuanStartupManager(
        api_base_url="http://127.0.0.1:8000",
        health_endpoint="/health",
        startup_command="echo starting...",
        startup_timeout_seconds=1,
        retry_interval_seconds=0.1,
        auto_start_service=True,
    )

    # Health check always fails (API unavailable)
    with patch.object(mgr, "check_health", return_value=False), \
         patch.object(mgr, "start_service") as mock_start:
        result = mgr.ensure_service_running()

        assert result["status"] == "failed_timeout"
        assert result["healthy"] is False
        assert result["automatic_fallback_disallowed"] is True
        assert "Retry Startup" in result["user_options"]
        assert "Use Blender Instead" in result["user_options"]
        assert mock_start.called
