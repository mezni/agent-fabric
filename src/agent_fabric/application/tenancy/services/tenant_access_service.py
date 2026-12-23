from agent_fabric.core.tenancy.value_objects.tenant_context import (
    TenantContext,
)


class TenantAccessService:
    def ensure_same_tenant(
        self,
        context: TenantContext,
        resource_tenant_id,
    ) -> None:
        if context.tenant_id != resource_tenant_id:
            raise TenantAccessDeniedError("Access to this resource is denied.")
