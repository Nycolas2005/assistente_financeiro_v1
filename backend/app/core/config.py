from functools import lru_cache
from pathlib import Path
from typing import Annotated
from uuid import UUID

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

BACKEND_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    app_name: str = "Personal Finance Assistant API"
    app_version: str = "0.1.0"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = (
        "postgresql+asyncpg://personal_finance:change-me-locally@localhost:5432/personal_finance"
    )
    cors_origins: str = "http://localhost:5173"
    enable_api_docs: bool = True
    log_level: str = "INFO"
    pluggy_base_url: str = "https://api.pluggy.ai"
    pluggy_client_id: SecretStr | None = None
    pluggy_client_secret: SecretStr | None = None
    pluggy_item_ids: Annotated[list[UUID], NoDecode] = Field(default_factory=list)

    model_config = SettingsConfigDict(
        env_file=(ROOT_ENV_FILE, BACKEND_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("pluggy_item_ids", mode="before")
    @classmethod
    def parse_item_ids(cls, value: str | list[UUID] | None) -> str | list[UUID]:
        if value is None or value == "":
            return []
        if isinstance(value, str):
            normalized = value.strip()
            if normalized.startswith("[") and normalized.endswith("]"):
                normalized = normalized[1:-1]
            return [
                item.strip().strip("\\\"'")
                for item in normalized.split(",")
                if item.strip().strip("\\\"'")
            ]
        return value

    @property
    def parsed_cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def pluggy_credentials_configured(self) -> bool:
        return all(
            value is not None and bool(value.get_secret_value())
            for value in (self.pluggy_client_id, self.pluggy_client_secret)
        )

    @property
    def pluggy_is_configured(self) -> bool:
        return self.pluggy_credentials_configured and bool(self.pluggy_item_ids)


@lru_cache
def get_settings() -> Settings:
    return Settings()
