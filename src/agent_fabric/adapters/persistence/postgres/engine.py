from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    create_async_engine,
)

from agent_fabric.config import get_settings


def create_database_engine() -> AsyncEngine:
    """Create the asynchronous PostgreSQL engine."""

    settings = get_settings()

    return create_async_engine(
        settings.database_url,
        #        echo=settings.app_debug,
        echo=False,
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_max_overflow,
        pool_pre_ping=True,
        pool_recycle=1800,
    )


engine = create_database_engine()
