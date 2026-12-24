from typing import Optional
from uuid import UUID

from agent_fabric.application.agents.exceptions import (
    AgentAlreadyExistsError,
    AgentArchivedError,
    AgentDraftNotFoundError,
    AgentNotFoundError,
    AgentPublicationError,
    AgentVersionNotFoundError,
    AgentDraftConflictError,
)
from agent_fabric.application.agents.policies.agent_registry_policy import (
    AgentRegistryPolicy,
)
from agent_fabric.application.agents.ports.agent_registry_repository import (
    AgentRegistryRepository,
)
from agent_fabric.core.agents.entities.agent_definition import AgentDefinition
from agent_fabric.core.agents.entities.agent_version import AgentVersion
from agent_fabric.core.tenancy.value_objects.tenant_context import TenantContext


class AgentRegistryAuthorization:
    """Application-layer authorization for the Agent Registry.

    Combines tenant membership, RBAC, and resource ownership to enforce
    that every operation is authorized against the authenticated user's
    tenant and permissions.

    This is the single point where authorization is enforced for the
    Agent Registry. Application services should call into this class
    before performing state transitions.
    """

    def __init__(
        self, policy: AgentRegistryPolicy, repository: AgentRegistryRepository
    ) -> None:
        self._policy = policy
        self._repository = repository

    # -----------------------------------------------------------------li
    # List / View
    # -----------------------------------------------------------------li

    async def authorize_list(self, context: TenantContext) -> None:
        """Authorize listing agents for the tenant."""
        await self._policy.can_list(context)

    async def authorize_view(
        self, context: TenantContext, agent_id: UUID
    ) -> AgentDefinition:
        """Authorize viewing an agent; returns the agent if authorized."""
        agent = await self._repository.get_by_id(
            agent_id=agent_id,
            tenant_id=context.tenant_id,
        )
        if agent is None:
            raise AgentNotFoundError("Agent not found.")
        await self._policy.can_view(context, agent)
        return agent

    # -----------------------------------------------------------------li
    # Create
    # -----------------------------------------------------------------li

    async def authorize_create(self, context: TenantContext) -> None:
        """Authorize creating a new agent draft."""
        await self._policy.can_create(context)

    # -----------------------------------------------------------------li
    # Update draft
    # -----------------------------------------------------------------li

    async def authorize_update_draft(
        self,
        context: TenantContext,
        agent_id: UUID,
    ) -> AgentDefinition:
        """Authorize updating an agent draft; returns the agent."""
        agent = await self._repository.get_by_id(
            agent_id=agent_id,
            tenant_id=context.tenant_id,
        )
        if agent is None:
            raise AgentNotFoundError("Agent not found.")
        if agent.status == AgentStatus.ARCHIVED:
            raise AgentArchivedError("Archived agents cannot be edited.")
        await self._policy.can_update(context, agent)
        return agent

    # -----------------------------------------------------------------li
    # Publish
    # -----------------------------------------------------------------li

    async def authorize_publish(
        self,
        context: TenantContext,
        agent_id: UUID,
    ) -> AgentVersion:
        """Authorize publishing an agent; returns the published version."""
        agent = await self._repository.get_by_id(
            agent_id=agent_id,
            tenant_id=context.tenant_id,
        )
        if agent is None:
            raise AgentNotFoundError("Agent not found.")
        await self._policy.can_publish(context, agent)
        # Execute publication inside the service; the policy check above
        # already ensures ownership + permission. The service's own method
        # will handle the transaction, version creation, etc.
        # Here we just return the agent so the caller can proceed.
        # The actual publish logic lives in AgentRegistryService.publish_draft().
        raise NotImplementedError(
            "Publication transition logic resides in AgentRegistryService. "
            "This method authorizes; the service executes."
        )

    # -----------------------------------------------------------------li
    # Archive
    # -----------------------------------------------------------------li

    async def authorize_archive(
        self,
        context: TenantContext,
        agent_id: UUID,
    ) -> AgentDefinition:
        """Authorize archiving an agent; returns the agent."""
        agent = await self._repository.get_by_id(
            agent_id=agent_id,
            tenant_id=context.tenant_id,
        )
        if agent is None:
            raise AgentNotFoundError("Agent not found.")
        await self._policy.can_archive(context, agent)
        return agent

    # -----------------------------------------------------------------li
    # Version access
    # -----------------------------------------------------------------li

    async def authorize_view_version(
        self,
        context: TenantContext,
        agent_id: UUID,
    ) -> None:
        """Authorize viewing versions for an agent."""
        agent = await self._repository.get_by_id(
            agent_id=agent_id,
            tenant_id=context.tenant_id,
        )
        if agent is None:
            raise AgentNotFoundError("Agent not found.")
        await self._policy.can_view_version(context, agent)

    async def authorize_get_version(
        self,
        context: TenantContext,
        agent_id: UUID,
        version_id: UUID,
    ) -> AgentVersion:
        """Authorize retrieving a specific version; returns the version."""
        agent = await self._repository.get_by_id(
            agent_id=agent_id,
            tenant_id=context.tenant_id,
        )
        if agent is None:
            raise AgentNotFoundError("Agent not found.")
        # Verify ownership through the parent agent
        version = await self._repository.get_version(
            tenant_id=context.tenant_id,
            agent_id=agent_id,
            version=version_id,  # simplified; actual impl may differ
        )
        if version is None:
            raise AgentVersionNotFoundError("Version not found.")
        await self._policy.can_view_version(context, agent)
        return version

    # -----------------------------------------------------------------li
    # Delete draft
    # -----------------------------------------------------------------li

    async def authorize_delete_draft(
        self,
        context: TenantContext,
        agent_id: UUID,
    ) -> None:
        """Authorize deleting an agent draft."""
        agent = await self._repository.get_by_id(
            agent_id=agent_id,
            tenant_id=context.tenant_id,
        )
        if agent is None:
            raise AgentNotFoundError("Agent not found.")
        await self._policy.can_delete_draft(context, agent)
