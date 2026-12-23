from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.persistence.postgres.models import (
    CredentialModel,
    UserModel,
)


class IAMRepository:
    """Persistence operations for local IAM authentication."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_user_by_email(self, email: str) -> UserModel | None:
        result = await self._session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: UUID) -> UserModel | None:
        result = await self._session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        return result.scalar_one_or_none()

    async def add_user(self, user: UserModel) -> None:
        self._session.add(user)

    async def get_credential_by_user_id(
        self,
        user_id: UUID,
    ) -> CredentialModel | None:
        result = await self._session.execute(
            select(CredentialModel).where(CredentialModel.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def add_credential(self, credential: CredentialModel) -> None:
        self._session.add(credential)
