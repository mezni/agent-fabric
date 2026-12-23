import asyncio

from agent_fabric.observability.health import (
    check_postgres,
    check_rabbitmq,
)


async def get_readiness_status() -> dict[str, bool]:
    """
    Check all mandatory infrastructure dependencies concurrently.
    """

    postgres_healthy, rabbitmq_healthy = await asyncio.gather(
        check_postgres(),
        check_rabbitmq(),
    )

    return {
        "postgres": postgres_healthy,
        "rabbitmq": rabbitmq_healthy,
    }
