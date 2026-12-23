from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.authentication.enums import PrincipalType
from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus
from agent_fabric.core.tenancy.exceptions import (
    TenantNotFoundError,
    TenantInactiveError,
    MembershipNotFoundError,
    MembershipInactiveError,
    TenantAccessDeniedError,
)
from agent_fabric.core.tenancy.entities.tenant_membership import TenantMembership
from agent_fabric.core.tenancy.ports.tenant_context_provider import (
    TenantContextProvider,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from uuid import UUID

from agent_fabric.core.tenancy.value_objects.tenant_context import TenantContext


class TenantContextService:
    """
    Service for establishing validated TenantContext.

    Validates tenant membership and principal type before returning context.
    All validation is explicit; the value object itself does not perform authorization.
    """

    def __init__(
        self,
        tenant_repository,
        membership_repository,
        unit_of_work,
    ) -> None:
        self._tenant_repository = tenant_repository
        self._membership_repository = membership_repository
        self._unit_of_work = unit_of_work

    async def establish(
        self,
        *,
        principal: AuthenticatedPrincipal,
        tenant_id: UUID,
    ) -> TenantContext:
        """
        Establish a validated TenantContext.

        Validation sequence:
        1. Validate principal type (require USER principal).
        2. Retrieve the tenant.
        3. Reject if tenant does not exist.
        4. Reject if tenant is not ACTIVE.
        5. Retrieve membership for (principal.principal_id, tenant_id).
        6. Reject if membership does not exist.
        7. Reject if membership is not ACTIVE.
        8. Construct and return TenantContext.

        Service identities are rejected from this user-membership path.
        """
        # 1. Validate principal type - require USER principal
        if principal.principal_type != PrincipalType.USER:
            raise TenantAccessDeniedError(
                "Only user principals are authorized for tenant membership context."
            )

        # 2. Retrieve the tenant
        tenant = await self._tenant_repository.get_by_id(tenant_id)
        if tenant is None:
            raise TenantNotFoundError(f"Tenant with id '{tenant_id}' not found.")

        # 3. Reject if tenant is not ACTIVE
        if tenant.status != TenantStatus.ACTIVE:
            raise TenantInactiveError(f"Tenant with id '{tenant_id}' is not active.")

        # 4. Retrieve membership for (principal.principal_id, tenant_id)
        membership = await self._membership_repository.get_by_user_and_tenant(
            principal.principal_id, tenant_id
        )
        if membership is None:
            raise MembershipNotFoundError(
                f"Membership for user '{principal.principal_id}' and tenant '{tenant_id}' not found."
            )

        # 5. Reject if membership is not ACTIVE
        if membership.status != MembershipStatus.ACTIVE:
            raise MembershipInactiveError(
                f"Membership for user '{principal.principal_id}' and tenant '{tenant_id}' is not active."
            )

        # 6. Construct and return TenantContext
        from datetime import datetime, UTC

        return TenantContext(
            tenant_id=tenant_id,
            principal=principal,
            established_at=datetime.now(UTC),
        )
