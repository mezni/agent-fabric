from typing import Protocol, runtime_checkable

from agent_fabric.core.identity.entities.user import User
from agent_fabric.core.identity.value_objects.email import Email


@runtime_checkable
class CredentialAuthenticator(Protocol):
    async def authenticate(
        self,
        *,
        email: Email,
        password: str,
    ) -> User | None:
        """
        Verify local credentials.

        Return an active authenticated user, or None when credentials
        are invalid or the account is not eligible for authentication.
        """
        ...
