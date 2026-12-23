from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.authorization.entities.role import Role
from agent_fabric.core.authorization.enums.role_scope_type import (
    RoleScopeType,
)


@dataclass(frozen=True, slots=True)
class RoleAssignment:
    role_id: UUID
    scope_type: RoleScopeType
    user_id: UUID | None = None
    service_identity_id: UUID | None = None
    scope_id: UUID | None = None
    assigned_by: UUID | None = None
    id: UUID = field(default_factory=uuid4)
    assigned_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        has_user = self.user_id is not None
        has_service_identity = self.service_identity_id is not None

        if has_user == has_service_identity:
            raise ValueError("A role assignment must reference exactly one principal.")

        if not isinstance(self.scope_type, RoleScopeType):
            raise TypeError("scope_type must be a RoleScopeType.")

        if self.scope_type == RoleScopeType.PLATFORM and self.scope_id is not None:
            raise ValueError("Platform assignments cannot have a scope_id.")

        if self.scope_type == RoleScopeType.TENANT and self.scope_id is None:
            raise ValueError("Tenant assignments require a scope_id.")

        if self.assigned_at.tzinfo is None:
            raise ValueError("assigned_at must be timezone-aware.")

    @classmethod
    def create(
        cls,
        *,
        role: Role,
        user_id: UUID | None = None,
        service_identity_id: UUID | None = None,
        scope_id: UUID | None = None,
        assigned_by: UUID | None = None,
    ) -> "RoleAssignment":
        return cls(
            role_id=role.id,
            scope_type=role.scope_type,
            user_id=user_id,
            service_identity_id=service_identity_id,
            scope_id=scope_id,
            assigned_by=assigned_by,
        )

    def validate_role_scope(self, role: Role) -> None:
        if self.role_id != role.id:
            raise ValueError("Assignment references a different role.")

        if self.scope_type != role.scope_type:
            raise ValueError("Assignment scope does not match role scope.")
