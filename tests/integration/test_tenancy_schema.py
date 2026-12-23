import pytest
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import AsyncConnection

from agent_fabric.adapters.persistence.postgres.engine import engine


@pytest.mark.asyncio
async def test_tenancy_tables_exist():
    async with engine.connect() as connection:
        table_names = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_table_names()
        )

    assert "tenants" in table_names
    assert "tenant_memberships" in table_names


@pytest.mark.asyncio
async def test_tenant_slug_is_unique():
    async with engine.begin() as connection:
        result = await connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM information_schema.table_constraints
                WHERE table_name = 'tenants'
                  AND constraint_type = 'UNIQUE'
                """
            )
        )

    assert result.scalar_one() >= 1
