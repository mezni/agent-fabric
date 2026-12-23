from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.persistence.postgres.repositories import (
    SQLAlchemyRepository,
)


class SQLAlchemyUnitOfWork:
    """
    SQLAlchemy implementation of the Unit of Work.

    One instance owns one session and coordinates all repositories
    participating in its transaction.
    """

    def __init__(self, session: AsyncSession | None = None) -> None:
        if session is None:
            from sqlalchemy.ext.asyncio import async_sessionmaker

            from agent_fabric.adapters.persistence.postgres.session import (
                AsyncSessionFactory,
            )

            self._session = AsyncSessionFactory()
        else:
            self._session = session
        self._entered = False

    async def __aenter__(self) -> Self:
        if self._entered:
            raise RuntimeError("Unit of Work cannot be entered twice")

        self._entered = True
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        try:
            if exc_type is not None:
                await self.rollback()
            else:
                try:
                    await self.commit()
                except BaseException:
                    await self.rollback()
                    raise
        finally:
            try:
                await self._session.close()
            finally:
                self._entered = False

        return False

    async def commit(self) -> None:
        self._ensure_active()
        await self._session.commit()

    async def rollback(self) -> None:
        self._ensure_active()
        await self._session.rollback()

    @property
    def session(self) -> AsyncSession:
        return self._session

    def _ensure_active(self) -> None:
        if not self._entered:
            raise RuntimeError("Unit of Work is not active")

    def repository(
        self,
        model: type,
    ) -> SQLAlchemyRepository:
        self._ensure_active()

        return SQLAlchemyRepository(
            session=self._session,
            model=model,
        )


PostgresUnitOfWork = SQLAlchemyUnitOfWork
