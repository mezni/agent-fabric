from typing import Protocol
from uuid import UUID

from agent_fabric.application.agents.exceptions import (
    AgentAlreadyExistsError,
    AgentArchivedError,
    AgentDraftNotFoundError,
    AgentNotFoundError,
    AgentPublicationError,
    AgentVersionNotFoundError,
)
from agent_fabric.application.agents.ports.agent_registry_repository import (
    AgentRegistryRepository,
)
from agent_fabric.core.agents.entities.agent_definition import AgentDefinition
from agent_fabric.core.agents.entities.agent_version import AgentVersion
from agent_fabric.core.tenancy.value_objects.tenant_context import TenantContext


class AgentRegistryPolicy(Protocol):
    """Policy contract for Agent Registry authorization.

    Each method receives the validated TenantContext and the relevant
    domain object (Agent or AgentVersion). Implementations combine
    authentication, tenant membership, RBAC, and resource ownership
    before permitting an operation.

    Design notes:
    - Authentication establishes who the caller is.
    - Tenant membership establishes which tenant the caller may act within.
    - RBAC establishes which operation the caller may perform.
    - Resource ownership establishes whether the agent/version belongs
      to that tenant.
    - The application policy combines these checks before performing the
      operation.
    - Do not use an agent's created_by field as a substitute for tenant
      ownership. Tenant ownership is the primary isolation boundary.
    """

    async def can_list(self, context: TenantContext) -> None:
        """Permission to list agents in the tenant."""
        ...

    async def can_view(
        self,
        context: TenantContext,
        agent: AgentDefinition,
    ) -> None:
        """Permission to view an agent."""
        ...

    async def can_create(self, context: TenantContext) -> None:
        """Permission to create a new agent (draft)."""
        ...

    async def can_update(
        self,
        context: TenantContext,
        agent: AgentDefinition,
    ) -> None:
        """Permission to update an agent draft."""
        ...

    async def can_publish(
        self,
        context: TenantContext,
        agent: AgentDefinition,
    ) -> None:
        """Permission to publish an agent draft."""
        ...

    async def can_archive(
        self,
        context: TenantContext,
        agent: AgentDefinition,
    ) -> None:
        """Permission to archive an agent."""
        ...

    async def can_view_version(
        self,
        context: TenantContext,
        agent: AgentDefinition,
    ) -> None:
        """Permission to view agent versions."""
        ...

    async def can_delete_draft(
        self,
        context: TenantContext,
        agent: AgentDefinition,
    ) -> None:
        """Permission to delete an agent draft."""
        ...
