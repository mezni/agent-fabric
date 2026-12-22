from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=None,
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Agent Fabric API"
    app_env: str = "development"
    app_debug: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
