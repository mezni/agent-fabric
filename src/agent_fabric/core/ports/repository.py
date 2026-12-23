from typing import Protocol, TypeVar, runtime_checkable


EntityT = TypeVar("EntityT")
IdT = TypeVar("IdT")


@runtime_checkable
class Repository(Protocol[EntityT, IdT]):
    """
    Persistence contract for application-level repositories.

    Implementations must not commit transactions. Transaction
    ownership belongs to the Unit of Work.
    """

    async def get_by_id(self, entity_id: IdT) -> EntityT | None: ...

    async def add(self, entity: EntityT) -> None: ...

    async def delete(self, entity: EntityT) -> None: ...

    async def list(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[EntityT]: ...
