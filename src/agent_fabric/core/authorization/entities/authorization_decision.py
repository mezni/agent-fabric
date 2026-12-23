from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID

from agent_fabric.core.authorization.enums.authorization_reason import (
    AuthorizationReason,
)
from agent_fabric.core.authorization.enums.role_scope_type import RoleScopeType
from agent_fabric.core.authorization.value_objects.permission_code import (
    PermissionCode,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)


@dataclass(frozen=True, slots=True)
class AuthorizationDecision:
    allowed: bool
    reason: AuthorizationReason
    principal: AuthenticatedPrincipal
    permission: PermissionCode
    scope_type: RoleScopeType
    scope_id: UUID | None = None
    evaluated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not isinstance(self.allowed, bool):
            raise TypeError("Authorization decision must be boolean.")

        if not isinstance(self.reason, AuthorizationReason):
            raise TypeError("Invalid authorization reason.")

        if self.allowed and self.reason is not AuthorizationReason.PERMISSION_GRANTED:
            raise ValueError("An allowed decision must have a granted reason.")

        if not self.allowed and self.reason is AuthorizationReason.PERMISSION_GRANTED:
            raise ValueError("A denied decision cannot have a granted reason.")

        if self.evaluated_at.tzinfo is None:
            raise ValueError("Decision timestamp must be timezone-aware.")
