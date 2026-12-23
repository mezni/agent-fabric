import pytest

from agent_fabric.observability.health import (
    check_postgres,
    check_rabbitmq,
)


@pytest.mark.asyncio
async def test_postgres_health_check() -> None:
    result = await check_postgres()

    assert result is True


@pytest.mark.asyncio
async def test_rabbitmq_health_check() -> None:
    result = await check_rabbitmq()

    assert result is True
