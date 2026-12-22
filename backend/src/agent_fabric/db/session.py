from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from agent_fabric.core.config import Settings


def create_database_engine(settings: Settings):
    """Create the async SQLAlchemy engine; connections are opened lazily."""
    return create_async_engine(
        settings.database_url,
        echo=settings.database_echo,
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_max_overflow,
        pool_pre_ping=True,
    )


def create_session_factory(engine):
    """Build an async session factory bound to the supplied engine."""
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db_session(request) -> AsyncIterator[AsyncSession]:
    """Yield a request-scoped database session."""
    session_factory = request.app.state.session_factory
    async with session_factory() as session:
        yield session
