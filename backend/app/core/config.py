"""Application configuration loaded from environment variables."""

from pathlib import Path
from urllib.parse import urlsplit

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Flower Market Intelligence API"
    database_url: str = ""
    cors_origins: str = "http://localhost:5173"
    price_csv_path: str = "datasets/flower_prices.csv"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = ""
    llm_timeout_seconds: float = Field(default=20.0, ge=1.0, le=120.0)

    @field_validator("price_csv_path")
    @classmethod
    def normalize_price_csv_path(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("price_csv_path must not be blank")
        return value

    @field_validator("llm_base_url")
    @classmethod
    def normalize_llm_base_url(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        if not value:
            raise ValueError("llm_base_url must not be blank")
        try:
            parsed = urlsplit(value)
            valid = (
                parsed.scheme in {"http", "https"}
                and bool(parsed.hostname)
                and parsed.username is None
                and parsed.password is None
                and parsed.query == ""
                and parsed.fragment == ""
            )
            _ = parsed.port
        except ValueError:
            valid = False
        if not valid:
            raise ValueError("llm_base_url must be an HTTP(S) URL with a hostname")
        return value

    @field_validator("cors_origins")
    @classmethod
    def normalize_cors_origins(cls, value: str) -> str:
        origins = [origin.strip().rstrip("/") for origin in value.split(",") if origin.strip()]
        if not origins:
            raise ValueError("cors_origins must contain at least one origin")
        if "*" in origins:
            raise ValueError("cors_origins must list explicit origins when credentials are enabled")
        for origin in origins:
            try:
                parsed = urlsplit(origin)
                valid = (
                    parsed.scheme in {"http", "https"}
                    and bool(parsed.hostname)
                    and parsed.path == ""
                    and parsed.query == ""
                    and parsed.fragment == ""
                    and parsed.username is None
                    and parsed.password is None
                )
                _ = parsed.port
            except ValueError:
                valid = False
            if not valid:
                raise ValueError(f"Invalid CORS origin: {origin}")
        return ",".join(origins)

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
