from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables and .env."""

    model_config = SettingsConfigDict(
        env_prefix="AGENT_FABRIC_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Agent Fabric API"
    app_version: str = "0.2.0"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    docs_enabled: bool = True
    cors_origins: list[str] = Field(default_factory=list)
    database_url: str = "postgresql+asyncpg://agent_fabric:agent_fabric@localhost:5432/agent_fabric"
    database_pool_size: int = 5
    database_max_overflow: int = 10
    database_echo: bool = False


@lru_cache

def get_settings() -> Settings:
    """Return a cached settings instance for dependency injection."""

    return Settings()
