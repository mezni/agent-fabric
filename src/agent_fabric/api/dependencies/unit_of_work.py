from collections.abc import AsyncIterator

from agent_fabric.adapters.persistence.postgres.session import (
    AsyncSessionFactory,
)
from agent_fabric.adapters.persistence.postgres.unit_of_work import (
    SQLAlchemyUnitOfWork,
)
from agent_fabric.core.ports.unit_of_work import UnitOfWork


async def get_unit_of_work() -> AsyncIterator[UnitOfWork]:
    session = AsyncSessionFactory()

    try:
        yield SQLAlchemyUnitOfWork(session)
    finally:
        # Ensure cleanup even if the application service did not
        # enter the Unit of Work.
        await session.close()
