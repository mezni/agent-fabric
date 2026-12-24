from __future__ import annotations

from datetime import datetime
from uuid import UUID


class TenantModelAssignment:
    """Controls which logical models a tenant may use.

    Unique constraint: (tenant_id, logical_model_id).
    A tenant assignment does not automatically authorize every agent or user.
    The gateway must still enforce the model access policy.
    """

    def __init__(
        self,
        *,
        id: UUID,
        tenant_id: UUID,
        logical_model_id: UUID,
        status: str = "enabled",
        created_at: datetime | None = None,
        created_by: UUID | None = None,
    ) -> None:
        self.id = id
        self.tenant_id = tenant_id
        self.logical_model_id = logical_model_id
        self.status = status
        self.created_at = created_at or datetime.now(datetime.UTC)
        self.created_by = created_by
