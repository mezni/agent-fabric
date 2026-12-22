import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from agent_fabric.core.config import Settings
from agent_fabric.db.session import create_database_engine


def test_settings_exposes_database_configuration():
    settings = Settings(database_url="sqlite+aiosqlite:///./test.db")
    assert settings.database_url.startswith("sqlite+aiosqlite://")
    assert settings.database_pool_size == 5


def test_engine_uses_configured_database_url():
    settings = Settings(database_url="sqlite+aiosqlite:///./test.db")
    engine = create_database_engine(settings)
    assert str(engine.url).startswith("sqlite+aiosqlite:")
    # Engine has no checked-out connection; disposal is covered by async integration tests.
    import asyncio

    asyncio.run(engine.dispose())


@pytest.mark.asyncio
async def test_async_database_connection():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))
            assert result.scalar_one() == 1
    finally:
        await engine.dispose()
