from typing import Protocol
from uuid import UUID

from agent_fabric.core.identity.entities.credential import Credential
from agent_fabric.core.identity.entities.user import User


class LocalIdentityRepository(Protocol):
    async def get_user_by_email(self, email: str) -> User | None:
        ...

    async def get_user_by_id(self, user_id: UUID) -> User | None:
        ...

    async def get_credential_by_user_id(
        self,
        user_id: UUID,
    ) -> Credential | None:
        ...

    async def add_user(self, user: User) -> None:
        ...

    async def add_credential(self, credential: Credential) -> None:
        ...
