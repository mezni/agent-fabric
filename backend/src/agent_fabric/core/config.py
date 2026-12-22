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
    oidc_enabled: bool = False
    oidc_issuer: str = ""
    oidc_audience: str = ""
    oidc_jwks_url: str = ""
    oidc_algorithm: str = "RS256"
    oidc_identity_provider: str = "entra_id"
    oidc_jwks_cache_seconds: int = 300
    oidc_clock_skew_seconds: int = 30


@lru_cache

def get_settings() -> Settings:
    """Return a cached settings instance for dependency injection."""

    return Settings()
