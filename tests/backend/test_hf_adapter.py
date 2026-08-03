import json
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.agents.character.hunyuan.artifacts import HunyuanRequest
from src.agents.character.hunyuan.config import HunyuanConfig
from src.agents.character.hunyuan.errors import HunyuanServerError
from src.agents.character.hunyuan.hf_adapter import HuggingFaceHunyuan3D21Adapter


def test_hf_adapter_cache_hit(tmp_path: Path) -> None:
    adapter = HuggingFaceHunyuan3D21Adapter(cache_dir=tmp_path)
    request = HunyuanRequest(prompt="Anime warrior girl", source_prompt_path="prompt.md")
    config = HunyuanConfig(mode="hf_space_remote", output_type="stl")

    cache_key = adapter._compute_cache_key(request, None)
    cached_file = tmp_path / f"hunyuan3d_2.1_{cache_key}.stl"
    cached_file.write_bytes(b"SOLID CACHED_STL\nENDSOLID\n")

    result, mesh = adapter.generate(request, config)

    assert result.status == "success"
    assert result.warnings == ["Asset loaded from local orchestrator cache."]
    assert mesh == b"SOLID CACHED_STL\nENDSOLID\n"


def test_hf_adapter_exponential_backoff_retry(tmp_path: Path) -> None:
    adapter = HuggingFaceHunyuan3D21Adapter(cache_dir=tmp_path)
    request = HunyuanRequest(prompt="Dragon figure", source_prompt_path="prompt.md")
    config = HunyuanConfig(mode="hf_space_remote", retry_count=2)

    with patch.object(adapter, "_submit_hf_space_job", side_effect=urllib.error.HTTPError("http://api", 429, "Too Many Requests", {}, None)) as mock_submit, \
         patch("time.sleep"):
        with pytest.raises(HunyuanServerError, match="Tencent Hunyuan3D 2.1 HF Space API failed after retries"):
            adapter.generate(request, config)

        assert mock_submit.call_count == 3  # Initial + 2 retries
