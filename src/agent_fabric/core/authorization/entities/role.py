from dataclasses import dataclass, field
from uuid import UUID, uuid4

from agent_fabric.core.authorization.enums.role_scope_type import (
    RoleScopeType,
)
from agent_fabric.core.authorization.value_objects.permission_code import (
    PermissionCode,
)


@dataclass(slots=True)
class Role:
    name: str
    scope_type: RoleScopeType
    description: str = ""
    permission_codes: frozenset[PermissionCode] = field(default_factory=frozenset)
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        self.name = self._validate_name(self.name)

        if not isinstance(self.scope_type, RoleScopeType):
            raise TypeError("scope_type must be a RoleScopeType.")

        self.description = self.description.strip()

        if len(self.description) > 500:
            raise ValueError("Role description cannot exceed 500 characters.")

        self.permission_codes = frozenset(self.permission_codes)

        if not all(isinstance(code, PermissionCode) for code in self.permission_codes):
            raise TypeError("All role permissions must be PermissionCode instances.")

    @staticmethod
    def _validate_name(name: str) -> str:
        normalized = name.strip()

        if not normalized:
            raise ValueError("Role name cannot be empty.")

        if len(normalized) > 150:
            raise ValueError("Role name cannot exceed 150 characters.")

        return normalized

    def grant_permission(self, permission: PermissionCode) -> None:
        if not isinstance(permission, PermissionCode):
            raise TypeError("permission must be a PermissionCode.")

        self.permission_codes = self.permission_codes | {permission}

    def revoke_permission(self, permission: PermissionCode) -> None:
        if not isinstance(permission, PermissionCode):
            raise TypeError("permission must be a PermissionCode.")

        self.permission_codes = self.permission_codes - {permission}

    def has_permission(self, permission: PermissionCode) -> bool:
        return permission in self.permission_codes

    def rename(self, name: str) -> None:
        self.name = self._validate_name(name)

    def update_description(self, description: str) -> None:
        normalized = description.strip()

        if len(normalized) > 500:
            raise ValueError("Role description cannot exceed 500 characters.")

        self.description = normalized
