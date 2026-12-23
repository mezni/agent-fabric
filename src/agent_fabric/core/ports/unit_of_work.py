from types import TracebackType
from typing import Protocol, Self


class UnitOfWork(Protocol):
    """
    Application-level transaction boundary.

    Concrete implementations provide repository access and
    transaction management.
    """

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...
