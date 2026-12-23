from dataclasses import dataclass, field
from uuid import UUID, uuid4

from agent_fabric.core.authorization.value_objects.permission_code import (
    PermissionCode,
)


@dataclass(frozen=True, slots=True)
class Permission:
    code: PermissionCode
    description: str
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not isinstance(self.code, PermissionCode):
            raise TypeError("code must be a PermissionCode.")

        description = self.description.strip()

        if not description:
            raise ValueError("Permission description cannot be empty.")

        if len(description) > 500:
            raise ValueError("Permission description cannot exceed 500 characters.")

        object.__setattr__(self, "description", description)
