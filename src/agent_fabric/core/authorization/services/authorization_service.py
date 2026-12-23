from uuid import UUID

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authentication.enums.principal_type import PrincipalType
from agent_fabric.core.authorization.entities.authorization_decision import (
    AuthorizationDecision,
)
from agent_fabric.core.authorization.entities.role_assignment import RoleAssignment
from agent_fabric.core.authorization.enums.authorization_reason import (
    AuthorizationReason,
)
from agent_fabric.core.authorization.ports.authorization_repository import (
    AuthorizationRepository,
)
from agent_fabric.core.authorization.value_objects.authorization_scope import (
    AuthorizationScope,
)
from agent_fabric.core.authorization.value_objects.permission_code import (
    PermissionCode,
)


class AuthorizationService:
    """Evaluates permissions for authenticated principals."""

    def __init__(self, repository: AuthorizationRepository) -> None:
        self._repository = repository

    async def authorize(
        self,
        principal: AuthenticatedPrincipal,
        permission: PermissionCode,
        scope: AuthorizationScope,
    ) -> AuthorizationDecision:
        if principal.principal_type is PrincipalType.USER:
            assignments = await self._repository.get_user_assignments(
                principal.principal_id
            )
        elif principal.principal_type is PrincipalType.SERVICE_IDENTITY:
            assignments = await self._repository.get_service_identity_assignments(
                principal.principal_id
            )
        else:
            return self._decision(
                False,
                AuthorizationReason.NO_ROLE_ASSIGNMENT,
                principal,
                permission,
                scope,
            )

        if not assignments:
            return self._decision(
                False,
                AuthorizationReason.NO_ROLE_ASSIGNMENT,
                principal,
                permission,
                scope,
            )

        matching_assignments = [
            assignment
            for assignment in assignments
            if (
                assignment.scope_type is scope.scope_type
                and assignment.scope_id == scope.scope_id
                and self._assignment_matches_principal(assignment, principal)
            )
        ]

        if not matching_assignments:
            return self._decision(
                False,
                AuthorizationReason.SCOPE_MISMATCH,
                principal,
                permission,
                scope,
            )

        role_not_found = False
        invalid_role_scope = False

        for assignment in matching_assignments:
            role = await self._repository.get_role(assignment.role_id)

            if role is None:
                role_not_found = True
                continue

            try:
                assignment.validate_role_scope(role)
            except ValueError:
                invalid_role_scope = True
                continue

            if role.has_permission(permission):
                return self._decision(
                    True,
                    AuthorizationReason.PERMISSION_GRANTED,
                    principal,
                    permission,
                    scope,
                )

        if invalid_role_scope:
            reason = AuthorizationReason.INVALID_ROLE_SCOPE
        elif role_not_found:
            reason = AuthorizationReason.ROLE_NOT_FOUND
        else:
            reason = AuthorizationReason.PERMISSION_NOT_GRANTED

        return self._decision(
            False,
            reason,
            principal,
            permission,
            scope,
        )

    @staticmethod
    def _assignment_matches_principal(
        assignment: RoleAssignment,
        principal: AuthenticatedPrincipal,
    ) -> bool:
        if principal.principal_type is PrincipalType.USER:
            return assignment.user_id == principal.principal_id

        if principal.principal_type is PrincipalType.SERVICE_IDENTITY:
            return assignment.service_identity_id == principal.principal_id

        return False

    @staticmethod
    def _decision(
        allowed: bool,
        reason: AuthorizationReason,
        principal: AuthenticatedPrincipal,
        permission: PermissionCode,
        scope: AuthorizationScope,
    ) -> AuthorizationDecision:
        return AuthorizationDecision(
            allowed=allowed,
            reason=reason,
            principal=principal,
            permission=permission,
            scope_type=scope.scope_type,
            scope_id=scope.scope_id,
        )
