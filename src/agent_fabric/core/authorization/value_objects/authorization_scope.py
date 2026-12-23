from dataclasses import dataclass
from uuid import UUID

from agent_fabric.core.authorization.enums.role_scope_type import RoleScopeType


@dataclass(frozen=True, slots=True)
class AuthorizationScope:
    scope_type: RoleScopeType
    scope_id: UUID | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.scope_type, RoleScopeType):
            raise TypeError("Invalid authorization scope type.")

        if self.scope_type is RoleScopeType.PLATFORM and self.scope_id is not None:
            raise ValueError("Platform scope must not have a scope ID.")

        if self.scope_type is RoleScopeType.TENANT and self.scope_id is None:
            raise ValueError("Tenant scope requires a scope ID.")

        if self.scope_id is not None and not isinstance(self.scope_id, UUID):
            raise TypeError("Scope ID must be a UUID.")
