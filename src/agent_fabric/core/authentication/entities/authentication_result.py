from dataclasses import dataclass
from datetime import UTC, datetime

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authentication.entities.identity_claims import (
    IdentityClaims,
)
from agent_fabric.core.authentication.enums.authentication_method import (
    AuthenticationMethod,
)


@dataclass(frozen=True, slots=True)
class AuthenticationResult:
    principal: AuthenticatedPrincipal
    method: AuthenticationMethod
    authenticated_at: datetime
    external_claims: IdentityClaims | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.principal, AuthenticatedPrincipal):
            raise TypeError("principal must be an AuthenticatedPrincipal.")

        if not isinstance(self.method, AuthenticationMethod):
            raise TypeError("method must be an AuthenticationMethod.")

        if self.authenticated_at.tzinfo is None:
            raise ValueError("authenticated_at must be timezone-aware.")

        if self.external_claims is not None:
            if self.method not in (
                AuthenticationMethod.OIDC,
                AuthenticationMethod.SAML,
            ):
                raise ValueError("External claims require OIDC or SAML authentication.")

            if self.external_claims.provider.value != self.method.value:
                raise ValueError(
                    "Authentication method does not match external provider."
                )

    @classmethod
    def create(
        cls,
        *,
        principal: AuthenticatedPrincipal,
        method: AuthenticationMethod,
        external_claims: IdentityClaims | None = None,
    ) -> "AuthenticationResult":
        return cls(
            principal=principal,
            method=method,
            authenticated_at=datetime.now(UTC),
            external_claims=external_claims,
        )
