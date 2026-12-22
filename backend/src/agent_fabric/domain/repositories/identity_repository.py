from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.domain.models.identity import Membership, User


class IdentityRepository:
    """Read-only identity and membership lookups for authentication."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_user_by_external_subject(
        self, *, identity_provider: str, subject: str
    ) -> User | None:
        statement = select(User).where(
            User.identity_provider == identity_provider,
            User.external_subject == subject,
            User.is_active.is_(True),
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_active_membership(
        self, *, user_id: UUID, client_id: UUID
    ) -> Membership | None:
        statement = select(Membership).where(
            Membership.user_id == user_id,
            Membership.client_id == client_id,
            Membership.status == "active",
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
