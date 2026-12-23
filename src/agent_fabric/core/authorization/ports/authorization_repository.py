from typing import Protocol, runtime_checkable
from uuid import UUID

from agent_fabric.core.authorization.entities.role import Role
from agent_fabric.core.authorization.entities.role_assignment import RoleAssignment


@runtime_checkable
class AuthorizationRepository(Protocol):
    async def get_user_assignments(
        self,
        user_id: UUID,
    ) -> list[RoleAssignment]: ...

    async def get_service_identity_assignments(
        self,
        service_identity_id: UUID,
    ) -> list[RoleAssignment]: ...

    async def get_role(self, role_id: UUID) -> Role | None: ...
