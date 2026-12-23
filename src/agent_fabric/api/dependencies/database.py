from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.persistence.postgres.session import (
    AsyncSessionFactory,
)


async def get_db_session() -> AsyncIterator[AsyncSession]:
    """
    Provide one SQLAlchemy session per API request.

    The session is closed automatically after the request completes.
    Transaction management will be handled by the Unit of Work
    introduced in a later implementation step.
    """
    async with AsyncSessionFactory() as session:
        yield session
