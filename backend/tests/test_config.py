import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_cors_origins_normalize_valid_explicit_origins():
    settings = Settings(cors_origins=" http://localhost:5173/ , https://example.com ")

    assert settings.cors_origins == "http://localhost:5173,https://example.com"


@pytest.mark.parametrize("origins", ["", "   ", "*", "localhost:5173", "https://example.com/path"])
def test_cors_origins_reject_invalid_or_wildcard_values(origins):
    with pytest.raises(ValidationError):
        Settings(cors_origins=origins)



def test_default_env_file_is_backend_directory():
    from pathlib import Path

    expected = Path(__file__).resolve().parents[1] / ".env"
    assert Path(Settings.model_config["env_file"]) == expected

@pytest.mark.parametrize("url", ["", "javascript:alert(1)", "ftp://example.com/v1", "https:///missing-host"])
def test_llm_base_url_rejects_non_http_or_invalid_urls(url):
    with pytest.raises(ValidationError):
        Settings(llm_base_url=url)


def test_llm_base_url_normalizes_valid_provider_url():
    settings = Settings(llm_base_url=" https://api.example.com/v1/ ")

    assert settings.llm_base_url == "https://api.example.com/v1"
