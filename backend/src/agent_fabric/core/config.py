from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Agent Fabric API"
    app_env: str = "development"
    app_debug: bool = False

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "agent_fabric"
    postgres_user: str = "agent_fabric"
    postgres_password: str = ""

    rabbitmq_host: str = "localhost"
    rabbitmq_port: int = 5672

    rustfs_endpoint_url: str = "http://localhost:9000"

    health_check_timeout_seconds: float = 2.0

    log_level: str = "INFO"
    log_format: str = "json"

    @property
    def database_url(self) -> str:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
