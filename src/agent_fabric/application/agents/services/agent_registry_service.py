from collections.abc import Mapping
from typing import Optional
from uuid import UUID, uuid4

from agent_fabric.application.agents.exceptions import (
    AgentAlreadyExistsError,
    AgentArchivedError,
    AgentDraftNotFoundError,
    AgentNotFoundError,
    AgentPublicationError,
    AgentVersionNotFoundError,
)
from agent_fabric.application.agents.policies.agent_registry_policy import (
    AgentRegistryPolicy,
)
from agent_fabric.application.agents.ports.agent_config_validator import (
    AgentConfigValidator,
)
from agent_fabric.application.agents.ports.agent_registry_repository import (
    AgentRegistryRepository,
)
from agent_fabric.application.agents.services.agent_registry_authorization import (
    AgentRegistryAuthorization,
)
from agent_fabric.core.agents.entities.agent_definition import AgentDefinition


#: Default no-op policy used when no explicit policy is provided.
#: In production, always inject a concrete policy via the dependency injection
#: container. This default allows existing tests and bootstrap usage to function
#: without requiring a full IAM wiring.
class _NoOpPolicy:
    """Minimal policy that permits all operations.

    This is a placeholder only for testing and bootstrap. It does NOT enforce
    any real authorization and should not be used in production.
    """

    async def can_list(self, context: ...) -> None:
        pass

    async def can_view(self, context: ..., agent: ...) -> None:
        pass

    async def can_create(self, context: ...) -> None:
        pass

    async def can_update(self, context: ..., agent: ...) -> None:
        pass

    async def authorize_publish(self, context: ..., agent: ...) -> None:
        pass

    async def can_archive(self, context: ..., agent: ...) -> None:
        pass

    async def can_view_version(self, context: ..., agent: ...) -> None:
        pass

    async def can_delete_draft(self, context: ..., agent: ...) -> None:
        pass


from agent_fabric.core.agents.entities.agent_draft import AgentDraft
from agent_fabric.core.agents.entities.agent_version import AgentVersion
from agent_fabric.core.agents.enums.agent_status import AgentStatus
from agent_fabric.core.agents.value_objects.agent_name import AgentName
from agent_fabric.core.agents.value_objects.agent_slug import AgentSlug
from agent_fabric.core.agents.value_objects.agent_description import (
    AgentDescription,
)
from agent_fabric.core.tenancy.value_objects.tenant_context import TenantContext


class AgentRegistryService:
    def __init__(
        self,
        repository: AgentRegistryRepository,
        validator: AgentConfigValidator,
        unit_of_work,
        authorization: Optional[AgentRegistryAuthorization] = None,
    ) -> None:
        self._repository = repository
        self._validator = validator
        self._unit_of_work = unit_of_work
        self._authorization = authorization or _NoOpPolicy()

    # -----------------------------------------------------------------li
    # List
    # -----------------------------------------------------------------li

    async def list_agents(
        self,
        *,
        context: TenantContext,
        offset: int = 0,
        limit: int = 100,
    ) -> list[AgentDefinition]:
        await self._authorization.authorize_list(context)
        async with self._unit_of_work:
            return await self._repository.list_agents(
                context.tenant_id,
                offset=offset,
                limit=limit,
            )

    async def authorize_list(self, context: TenantContext) -> None:
        """Public alias for policy-based listing check."""
        await self._authorization.authorize_list(context)

    # -----------------------------------------------------------------li
    # View
    # -----------------------------------------------------------------li

    async def get_agent(
        self,
        *,
        context: TenantContext,
        agent_id: UUID,
    ) -> AgentDefinition:
        await self._authorization.authorize_view(context, agent_id)
        async with self._unit_of_work:
            agent = await self._repository.get_by_id(
                agent_id=agent_id,
                tenant_id=context.tenant_id,
            )
            if agent is None:
                raise AgentNotFoundError("Agent not found.")
            return agent

    async def authorize_view(self, context: TenantContext, agent_id: UUID) -> None:
        """Public alias for policy-based viewing check."""
        await self._authorization.authorize_view(context, agent_id)

    # -----------------------------------------------------------------li
    # Create
    # -----------------------------------------------------------------li

    async def create_agent(
        self,
        *,
        context: TenantContext,
        configuration: Mapping[str, object],
    ) -> AgentDefinition:
        await self._authorization.authorize_create(context)
        normalized = self._validator.validate(configuration)
        agent_config = normalized["agent"]

        if not isinstance(agent_config, dict):
            raise AgentPublicationError("Invalid agent configuration.")

        slug = AgentSlug(agent_config["slug"])

        async with self._unit_of_work:
            existing = await self._repository.get_agent_by_slug(
                context.tenant_id,
                slug.value,
            )

            if existing is not None:
                raise AgentAlreadyExistsError("An agent with this slug already exists.")

            agent = AgentDefinition(
                tenant_id=context.tenant_id,
                name=AgentName(agent_config["name"]),
                slug=slug,
                description=AgentDescription(agent_config.get("description", "")),
            )

            draft = AgentDraft(
                agent_id=agent.id,
                tenant_id=context.tenant_id,
                configuration_json=self._to_json(normalized),
            )

            await self._repository.add_agent(agent)
            await self._repository.add_draft(draft)

            return agent

    # -----------------------------------------------------------------li
    # Update draft
    # -----------------------------------------------------------------li

    async def update_draft(
        self,
        *,
        context: TenantContext,
        agent_id: UUID,
        configuration: Mapping[str, object],
        expected_revision: int,
        updated_by: UUID,
    ) -> AgentDraft:
        await self._authorization.authorize_update_draft(context, agent_id)
        normalized = self._validator.validate(configuration)

        async with self._unit_of_work:
            agent = await self._repository.lock_agent(
                context.tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            if agent.status == AgentStatus.ARCHIVED:
                raise AgentArchivedError("Archived agents cannot be edited.")

            draft = await self._repository.get_draft(
                context.tenant_id,
                agent_id,
            )

            if draft is None:
                raise AgentDraftNotFoundError("Agent draft not found.")

            if draft.revision != expected_revision:
                from agent_fabric.application.agents.exceptions import (
                    AgentDraftConflictError,
                )

                raise AgentDraftConflictError("The draft revision is outdated.")

            draft.update_configuration(
                self._to_json(normalized),
                updated_by=updated_by,
            )

            await self._repository.save_draft(
                draft,
                expected_revision=expected_revision,
            )

            return draft

    # -----------------------------------------------------------------li
    # Publish
    # -----------------------------------------------------------------li

    async def publish_draft(
        self,
        *,
        context: TenantContext,
        agent_id: UUID,
        published_by: UUID,
        expected_revision: int,
    ) -> AgentVersion:
        await self._authorization.authorize_publish(context, agent_id)

        async with self._unit_of_work:
            agent = await self._repository.lock_agent(
                context.tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            if agent.status == AgentStatus.ARCHIVED:
                raise AgentArchivedError("Archived agents cannot be published.")

            draft = await self._repository.get_draft(
                context.tenant_id,
                agent_id,
            )

            if draft is None:
                raise AgentDraftNotFoundError("Agent draft not found.")

            if draft.revision != expected_revision:
                from agent_fabric.application.agents.exceptions import (
                    AgentDraftConflictError,
                )

                raise AgentDraftConflictError("The draft revision is outdated.")

            try:
                normalized = self._validator.validate(
                    self._from_json(draft.configuration_json)
                )
            except Exception as exc:
                raise AgentPublicationError(
                    "The draft configuration is invalid."
                ) from exc

            next_version = await self._repository.get_next_version_number(
                context.tenant_id,
                agent_id,
            )

            version = AgentVersion.create(
                agent_id=agent_id,
                tenant_id=context.tenant_id,
                version=next_version,
                configuration_json=self._to_json(normalized),
                published_by=published_by,
            )

            agent.activate()

            await self._repository.add_version(version)
            await self._repository.save_agent(agent)
            await self._repository.delete_draft(
                context.tenant_id,
                agent_id,
            )

            return version

    # -----------------------------------------------------------------li
    # Version retrieval
    # -----------------------------------------------------------------li

    async def get_version(
        self,
        *,
        context: TenantContext,
        agent_id: UUID,
        version: int,
    ) -> AgentVersion:
        await self._authorization.authorize_get_version(context, agent_id, version)
        async with self._unit_of_work:
            result = await self._repository.get_version(
                context.tenant_id,
                agent_id,
                version,
            )

            if result is None:
                raise AgentVersionNotFoundError("Agent version not found.")

            return result

    async def authorize_get_version(
        self,
        context: TenantContext,
        agent_id: UUID,
        version: int,
    ) -> None:
        """Public alias for policy-based version checking."""
        await self._authorization.authorize_get_version(context, agent_id, version)

    # -----------------------------------------------------------------li
    # List versions
    # -----------------------------------------------------------------li

    async def list_versions(
        self,
        *,
        context: TenantContext,
        agent_id: UUID,
    ) -> list[AgentVersion]:
        await self._authorization.authorize_view(context)  # view agent first
        async with self._unit_of_work:
            agent = await self._repository.get_by_id(
                agent_id=agent_id,
                tenant_id=context.tenant_id,
            )
            if agent is None:
                raise AgentNotFoundError("Agent not found.")
            return await self._repository.list_versions(
                context.tenant_id,
                agent_id,
            )

    # -----------------------------------------------------------------li
    # Archive
    # -----------------------------------------------------------------li

    async def archive_agent(
        self,
        *,
        context: TenantContext,
        agent_id: UUID,
    ) -> None:
        await self._authorization.authorize_archive(context, agent_id)
        async with self._unit_of_work:
            agent = await self._repository.lock_agent(
                context.tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            agent.archive()
            await self._repository.save_agent(agent)

    # -----------------------------------------------------------------li
    # JSON helpers
    # -----------------------------------------------------------------li

    @staticmethod
    def _to_json(configuration: Mapping[str, object]) -> str:
        import json

        return json.dumps(
            configuration,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )

    @staticmethod
    def _from_json(configuration_json: str) -> dict[str, object]:
        import json

        result = json.loads(configuration_json)

        if not isinstance(result, dict):
            raise ValueError("Configuration must be a JSON object.")

        return result
