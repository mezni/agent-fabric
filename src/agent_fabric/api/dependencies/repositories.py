from collections.abc import Callable
from typing import TypeVar

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.persistence.postgres.base import Base
from agent_fabric.adapters.persistence.postgres.repositories import (
    SQLAlchemyRepository,
)
from agent_fabric.api.dependencies.database import get_db_session


ModelT = TypeVar("ModelT", bound=Base)
IdT = TypeVar("IdT")


def create_repository_dependency(
    model: type[ModelT],
) -> Callable:
    """
    Create a FastAPI dependency for a SQLAlchemy-backed repository.

    A new repository is created for each request and uses the
    request-scoped database session.
    """

    async def get_repository(
        session: AsyncSession = Depends(get_db_session),
    ) -> SQLAlchemyRepository[ModelT, IdT]:
        return SQLAlchemyRepository(session=session, model=model)

    return get_repository
