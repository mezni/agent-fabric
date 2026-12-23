from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)


@dataclass(frozen=True, slots=True)
class TenantContext:
    tenant_id: UUID
    principal: AuthenticatedPrincipal
    established_at: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.tenant_id, UUID):
            raise TypeError("Tenant ID must be a UUID.")

        if not isinstance(self.principal, AuthenticatedPrincipal):
            raise TypeError("Invalid authenticated principal.")

        if self.established_at.tzinfo is None:
            raise ValueError("Tenant context timestamp must be timezone-aware.")

    @classmethod
    def create(
        cls,
        tenant_id: UUID,
        principal: AuthenticatedPrincipal,
    ) -> "TenantContext":
        return cls(
            tenant_id=tenant_id,
            principal=principal,
            established_at=datetime.now(UTC),
        )
