from src.agents.character.hunyuan.config import HunyuanConfig, load_hunyuan_config


def test_hunyuan_config_defaults_to_dry_run(monkeypatch) -> None:
    monkeypatch.delenv("STL_CREATOR_HUNYUAN_MODE", raising=False)
    monkeypatch.delenv("STL_CREATOR_HUNYUAN_API_URL", raising=False)

    config = load_hunyuan_config()

    assert config.mode == "dry_run"
    assert config.api_url == "http://127.0.0.1:8080"
    assert config.timeout_seconds == 600
    assert config.output_type == "glb"
    assert config.text_supported is False


def test_hunyuan_config_reads_environment(monkeypatch) -> None:
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_MODE", "api_server")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_API_URL", "http://localhost:9090")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_TIMEOUT_SECONDS", "30")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_OUTPUT_TYPE", "obj")
    monkeypatch.setenv("STL_CREATOR_HUNYUAN_TEXT_SUPPORTED", "true")

    config = load_hunyuan_config()

    assert config == HunyuanConfig(
        mode="api_server",
        api_url="http://localhost:9090",
        timeout_seconds=30,
        output_type="obj",
        text_supported=True,
    )
