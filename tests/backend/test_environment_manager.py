import os
from pathlib import Path

from src.shared.environment import CACHE_FILE, EnvironmentManager


def test_environment_manager_service_checks() -> None:
    mgr = EnvironmentManager()
    statuses = mgr.check_all_services()

    assert "Backend API" in statuses
    assert "Frontend" in statuses
    assert "Hunyuan3D API" in statuses
    assert "CadQuery" in statuses
    assert "Blender" in statuses
    assert "Validation Service" in statuses
    assert "Workspace" in statuses
    assert "Skill Packs" in statuses
    assert "Templates" in statuses


def test_environment_manager_formatted_report() -> None:
    mgr = EnvironmentManager()
    statuses = mgr.check_all_services()
    report = mgr.format_startup_report(statuses, True)

    assert "====================================" in report
    assert "AI STL Studio Environment" in report
    assert "Backend API" in report
    assert "Frontend" in report
    assert "Hunyuan3D API" in report
    assert "CadQuery" in report
    assert "Blender" in report
    assert "Validation Service" in report
    assert "Workspace" in report
    assert "Skill Packs" in report
    assert "Templates" in report
    assert "Environment Status" in report
    assert "READY" in report


def test_environment_manager_initialize_and_caching() -> None:
    mgr = EnvironmentManager()

    if CACHE_FILE.exists():
        CACHE_FILE.unlink()

    res = mgr.initialize_environment()

    assert res["overall_status"] == "READY"
    assert res["cached"] is True
    assert CACHE_FILE.exists()

    # Fast cached check
    assert mgr.is_cached_ready() is True
    cached_state = mgr.get_cached_state()
    assert cached_state is not None
    assert cached_state["overall_status"] == "READY"
