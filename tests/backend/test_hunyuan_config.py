from src.agents.character.hunyuan.config import HunyuanConfig, load_hunyuan_config


def test_hunyuan_config_defaults_to_hf_space_remote(monkeypatch) -> None:
    monkeypatch.delenv("STL_CREATOR_HUNYUAN_MODE", raising=False)
    monkeypatch.delenv("STL_CREATOR_HUNYUAN_API_URL", raising=False)

    config = load_hunyuan_config()

    assert config.mode == "hf_space_remote"
    assert config.api_url == "https://tencent-hunyuan3d-2-1.hf.space"
    assert config.timeout_seconds == 300
    assert config.output_type == "glb"
    assert config.text_supported is True


def test_hunyuan_config_reads_environment(monkeypatch) -> None:
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_MODE", "hf_space_remote")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_API_URL", "https://custom.hf.space")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_TIMEOUT_SECONDS", "30")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_OUTPUT_TYPE", "obj")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_TEXT_SUPPORTED", "true")

    config = load_hunyuan_config()

    assert config == HunyuanConfig(
        mode="hf_space_remote",
        api_url="https://custom.hf.space",
        timeout_seconds=30,
        output_type="obj",
        text_supported=True,
    )


def test_hunyuan_config_dry_run_mode_is_valid(monkeypatch) -> None:
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_MODE", "dry_run")

    config = load_hunyuan_config()

    assert config.mode == "dry_run"


def test_hunyuan_config_disabled_mode_is_valid(monkeypatch) -> None:
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_MODE", "disabled")

    config = load_hunyuan_config()

    assert config.mode == "disabled"


def test_hunyuan_config_unknown_mode_falls_back_to_hf_space_remote(monkeypatch) -> None:
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_MODE", "api_server")

    config = load_hunyuan_config()

    # Unknown modes are silently normalised to the safe default
    assert config.mode == "hf_space_remote"
