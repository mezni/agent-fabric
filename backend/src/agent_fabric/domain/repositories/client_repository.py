from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.domain.models.client import Client


class ClientRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, client_id: UUID) -> Client | None:
        return await self.session.get(Client, client_id)

    async def get_by_slug(self, slug: str) -> Client | None:
        result = await self.session.execute(select(Client).where(Client.slug == slug))
        return result.scalar_one_or_none()

    async def list(self, *, limit: int = 100, offset: int = 0) -> list[Client]:
        result = await self.session.execute(
            select(Client).order_by(Client.name).limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def add(self, client: Client) -> Client:
        self.session.add(client)
        await self.session.flush()
        return client
