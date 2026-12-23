from sqlalchemy import text

from agent_fabric.adapters.persistence.postgres import engine


async def test_postgres_connection():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))

        assert result.scalar_one() == 1


async def test_postgres_version():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT version()"))

        version = result.scalar_one()

        assert "PostgreSQL" in version
