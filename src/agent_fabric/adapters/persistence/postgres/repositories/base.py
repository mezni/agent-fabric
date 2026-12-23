from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.persistence.postgres.base import Base


ModelT = TypeVar("ModelT", bound=Base)
IdT = TypeVar("IdT")


class SQLAlchemyRepository(Generic[ModelT, IdT]):
    """
    Generic SQLAlchemy repository implementation.

    This class belongs to the infrastructure layer. Application
    services should depend on Repository, not this implementation.
    """

    def __init__(
        self,
        session: AsyncSession,
        model: type[ModelT],
    ) -> None:
        self.session = session
        self.model = model

    async def get_by_id(self, entity_id: IdT) -> ModelT | None:
        return await self.session.get(self.model, entity_id)

    async def add(self, entity: ModelT) -> None:
        self.session.add(entity)

    async def delete(self, entity: ModelT) -> None:
        await self.session.delete(entity)

    async def list(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[ModelT]:
        if offset < 0:
            raise ValueError("offset cannot be negative")

        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")

        statement = select(self.model).offset(offset).limit(limit)

        result = await self.session.scalars(statement)
        return list(result.all())
