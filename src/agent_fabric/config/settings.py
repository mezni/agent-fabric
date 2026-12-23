from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Agent Fabric"
    app_env: str = "development"
    app_debug: bool = False
    app_host: str = "127.0.0.1"
    app_port: int = 8000

    # Database
    database_url: str

    # Message broker
    rabbitmq_url: str

    # Database connection pool
    database_pool_size: int = 5
    database_max_overflow: int = 10

    # JWT access-token configuration
    jwt_private_key_path: str | None = None
    jwt_public_key_path: str | None = None
    jwt_issuer: str = "https://agent-fabric.local"
    jwt_audience: str = "agent-fabric-api"
    jwt_access_token_ttl_seconds: int = 900

    @property
    def jwt_configuration_is_valid(self) -> bool:
        return bool(
            self.jwt_private_key_path
            and self.jwt_public_key_path
            and self.jwt_issuer.strip()
            and self.jwt_audience.strip()
            and self.jwt_access_token_ttl_seconds > 0
        )

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.app_env.lower() == "development"


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings."""
    return Settings()
