from collections.abc import Mapping
from uuid import UUID, uuid4

from agent_fabric.application.agents.exceptions import (
    AgentAlreadyExistsError,
    AgentArchivedError,
    AgentDraftNotFoundError,
    AgentNotFoundError,
    AgentPublicationError,
    AgentVersionNotFoundError,
)
from agent_fabric.application.agents.ports.agent_config_validator import (
    AgentConfigValidator,
)
from agent_fabric.application.agents.ports.agent_registry_repository import (
    AgentRegistryRepository,
)
from agent_fabric.core.agents.entities.agent_definition import AgentDefinition
from agent_fabric.core.agents.entities.agent_draft import AgentDraft
from agent_fabric.core.agents.entities.agent_version import AgentVersion
from agent_fabric.core.agents.enums.agent_status import AgentStatus
from agent_fabric.core.agents.value_objects.agent_name import AgentName
from agent_fabric.core.agents.value_objects.agent_slug import AgentSlug
from agent_fabric.core.agents.value_objects.agent_description import (
    AgentDescription,
)


class AgentRegistryService:
    def __init__(
        self,
        repository: AgentRegistryRepository,
        validator: AgentConfigValidator,
        unit_of_work,
    ) -> None:
        self._repository = repository
        self._validator = validator
        self._unit_of_work = unit_of_work

    async def create_agent(
        self,
        *,
        tenant_id: UUID,
        configuration: Mapping[str, object],
    ) -> AgentDefinition:
        normalized = self._validator.validate(configuration)
        agent_config = normalized["agent"]

        if not isinstance(agent_config, dict):
            raise AgentPublicationError("Invalid agent configuration.")

        slug = AgentSlug(agent_config["slug"])

        async with self._unit_of_work:
            existing = await self._repository.get_agent_by_slug(
                tenant_id,
                slug.value,
            )

            if existing is not None:
                raise AgentAlreadyExistsError("An agent with this slug already exists.")

            agent = AgentDefinition(
                tenant_id=tenant_id,
                name=AgentName(agent_config["name"]),
                slug=slug,
                description=AgentDescription(agent_config.get("description", "")),
            )

            draft = AgentDraft(
                agent_id=agent.id,
                tenant_id=tenant_id,
                configuration_json=self._to_json(normalized),
            )

            await self._repository.add_agent(agent)
            await self._repository.add_draft(draft)

            return agent

    async def get_agent(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> AgentDefinition:
        async with self._unit_of_work:
            agent = await self._repository.get_agent(
                tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            return agent

    async def list_agents(
        self,
        *,
        tenant_id: UUID,
        offset: int = 0,
        limit: int = 100,
    ) -> list[AgentDefinition]:
        async with self._unit_of_work:
            return await self._repository.list_agents(
                tenant_id,
                offset=offset,
                limit=limit,
            )

    async def update_draft(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
        configuration: Mapping[str, object],
        expected_revision: int,
        updated_by: UUID,
    ) -> AgentDraft:
        normalized = self._validator.validate(configuration)

        async with self._unit_of_work:
            agent = await self._repository.lock_agent(
                tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            if agent.status == AgentStatus.ARCHIVED:
                raise AgentArchivedError("Archived agents cannot be edited.")

            draft = await self._repository.get_draft(
                tenant_id,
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

    async def publish_draft(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
        published_by: UUID,
        expected_revision: int,
    ) -> AgentVersion:
        async with self._unit_of_work:
            agent = await self._repository.lock_agent(
                tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            if agent.status == AgentStatus.ARCHIVED:
                raise AgentArchivedError("Archived agents cannot be published.")

            draft = await self._repository.get_draft(
                tenant_id,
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
                tenant_id,
                agent_id,
            )

            version = AgentVersion.create(
                agent_id=agent_id,
                tenant_id=tenant_id,
                version=next_version,
                configuration_json=self._to_json(normalized),
                published_by=published_by,
            )

            agent.activate()

            await self._repository.add_version(version)
            await self._repository.save_agent(agent)
            await self._repository.delete_draft(
                tenant_id,
                agent_id,
            )

            return version

    async def get_version(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
        version: int,
    ) -> AgentVersion:
        async with self._unit_of_work:
            result = await self._repository.get_version(
                tenant_id,
                agent_id,
                version,
            )

            if result is None:
                raise AgentVersionNotFoundError("Agent version not found.")

            return result

    async def list_versions(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> list[AgentVersion]:
        async with self._unit_of_work:
            agent = await self._repository.get_agent(
                tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            return await self._repository.list_versions(
                tenant_id,
                agent_id,
            )

    async def archive_agent(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> None:
        async with self._unit_of_work:
            agent = await self._repository.lock_agent(
                tenant_id,
                agent_id,
            )

            if agent is None:
                raise AgentNotFoundError("Agent not found.")

            agent.archive()
            await self._repository.save_agent(agent)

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
