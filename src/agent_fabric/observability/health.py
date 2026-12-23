import asyncio

import aio_pika
from sqlalchemy import text

from agent_fabric.adapters.persistence.postgres.engine import engine
from agent_fabric.config import get_settings


HEALTH_CHECK_TIMEOUT_SECONDS = 3.0


async def check_postgres() -> bool:
    """Check whether PostgreSQL accepts a simple query."""

    try:

        async def execute_check() -> None:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))

        await asyncio.wait_for(
            execute_check(),
            timeout=HEALTH_CHECK_TIMEOUT_SECONDS,
        )
        return True

    except Exception:
        return False


async def check_rabbitmq() -> bool:
    """Check whether RabbitMQ accepts an AMQP connection."""

    connection = None

    try:
        settings = get_settings()

        connection = await asyncio.wait_for(
            aio_pika.connect(settings.rabbitmq_url),
            timeout=HEALTH_CHECK_TIMEOUT_SECONDS,
        )

        return not connection.is_closed

    except Exception:
        return False

    finally:
        if connection is not None and not connection.is_closed:
            try:
                await asyncio.wait_for(
                    connection.close(),
                    timeout=HEALTH_CHECK_TIMEOUT_SECONDS,
                )
            except Exception:
                # Closing a health-check connection must not
                # expose internal errors in the HTTP response.
                pass
