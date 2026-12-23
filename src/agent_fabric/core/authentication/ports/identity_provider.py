from typing import Protocol, runtime_checkable

from agent_fabric.core.authentication.entities.identity_claims import (
    IdentityClaims,
)


@runtime_checkable
class IdentityProvider(Protocol):
    async def verify_identity_token(
        self,
        identity_token: str,
    ) -> IdentityClaims:
        """Validate an external identity token and return verified claims."""
        ...
