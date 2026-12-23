from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from agent_fabric.adapters.persistence.postgres.engine import engine


AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)
