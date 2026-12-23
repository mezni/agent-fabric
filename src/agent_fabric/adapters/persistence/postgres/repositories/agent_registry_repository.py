import json
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.persistence.postgres.models.agent_model import (
    AgentModel,
)
from agent_fabric.adapters.persistence.postgres.models.agent_draft_model import (
    AgentDraftModel,
)
from agent_fabric.adapters.persistence.postgres.models.agent_version_model import (
    AgentVersionModel,
)
from agent_fabric.application.agents.exceptions import (
    AgentDraftConflictError,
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


class PostgresAgentRegistryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @staticmethod
    def _to_agent(model: AgentModel) -> AgentDefinition:
        return AgentDefinition(
            id=model.id,
            tenant_id=model.tenant_id,
            name=AgentName(model.name),
            slug=AgentSlug(model.slug),
            description=AgentDescription(model.description),
            status=AgentStatus(model.status),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _to_draft(model: AgentDraftModel) -> AgentDraft:
        return AgentDraft(
            id=model.id,
            agent_id=model.agent_id,
            tenant_id=model.tenant_id,
            configuration_json=json.dumps(
                model.configuration,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            ),
            based_on_version=model.based_on_version,
            revision=model.revision,
            updated_by=model.updated_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _to_version(model: AgentVersionModel) -> AgentVersion:
        return AgentVersion(
            id=model.id,
            agent_id=model.agent_id,
            tenant_id=model.tenant_id,
            version=model.version,
            configuration_json=json.dumps(
                model.configuration,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            ),
            checksum=model.checksum,
            published_by=model.published_by,
            published_at=model.published_at,
        )

    async def add_agent(self, agent: AgentDefinition) -> None:
        self._session.add(
            AgentModel(
                id=agent.id,
                tenant_id=agent.tenant_id,
                name=agent.name.value,
                slug=agent.slug.value,
                description=agent.description.value,
                status=agent.status.value,
                created_at=agent.created_at,
                updated_at=agent.updated_at,
            )
        )

    async def get_agent(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> AgentDefinition | None:
        result = await self._session.scalar(
            select(AgentModel).where(
                AgentModel.tenant_id == tenant_id,
                AgentModel.id == agent_id,
            )
        )
        return self._to_agent(result) if result else None

    async def get_agent_by_slug(
        self,
        tenant_id: UUID,
        slug: str,
    ) -> AgentDefinition | None:
        result = await self._session.scalar(
            select(AgentModel).where(
                AgentModel.tenant_id == tenant_id,
                AgentModel.slug == slug,
            )
        )
        return self._to_agent(result) if result else None

    async def list_agents(
        self,
        tenant_id: UUID,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[AgentDefinition]:
        if offset < 0 or not 1 <= limit <= 500:
            raise ValueError("Invalid pagination parameters.")

        result = await self._session.scalars(
            select(AgentModel)
            .where(AgentModel.tenant_id == tenant_id)
            .order_by(AgentModel.created_at.desc(), AgentModel.id)
            .offset(offset)
            .limit(limit)
        )
        return [self._to_agent(item) for item in result]

    async def save_agent(self, agent: AgentDefinition) -> None:
        await self._session.execute(
            update(AgentModel)
            .where(
                AgentModel.tenant_id == agent.tenant_id,
                AgentModel.id == agent.id,
            )
            .values(
                name=agent.name.value,
                slug=agent.slug.value,
                description=agent.description.value,
                status=agent.status.value,
                updated_at=agent.updated_at,
            )
        )

    async def get_draft(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> AgentDraft | None:
        result = await self._session.scalar(
            select(AgentDraftModel).where(
                AgentDraftModel.tenant_id == tenant_id,
                AgentDraftModel.agent_id == agent_id,
            )
        )
        return self._to_draft(result) if result else None

    async def add_draft(self, draft: AgentDraft) -> None:
        self._session.add(
            AgentDraftModel(
                id=draft.id,
                tenant_id=draft.tenant_id,
                agent_id=draft.agent_id,
                configuration=json.loads(draft.configuration_json),
                based_on_version=draft.based_on_version,
                revision=draft.revision,
                updated_by=draft.updated_by,
                created_at=draft.created_at,
                updated_at=draft.updated_at,
            )
        )

    async def save_draft(
        self,
        draft: AgentDraft,
        *,
        expected_revision: int,
    ) -> None:
        statement = (
            update(AgentDraftModel)
            .where(
                AgentDraftModel.tenant_id == draft.tenant_id,
                AgentDraftModel.agent_id == draft.agent_id,
                AgentDraftModel.revision == expected_revision,
            )
            .values(
                configuration=json.loads(draft.configuration_json),
                revision=draft.revision,
                updated_by=draft.updated_by,
                updated_at=draft.updated_at,
            )
        )

        result = await self._session.execute(statement)

        if result.rowcount != 1:
            raise AgentDraftConflictError("The draft was modified by another request.")

    async def get_next_version_number(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> int:
        current = await self._session.scalar(
            select(func.max(AgentVersionModel.version)).where(
                AgentVersionModel.tenant_id == tenant_id,
                AgentVersionModel.agent_id == agent_id,
            )
        )
        return (current or 0) + 1

    async def add_version(self, version: AgentVersion) -> None:
        self._session.add(
            AgentVersionModel(
                id=version.id,
                tenant_id=version.tenant_id,
                agent_id=version.agent_id,
                version=version.version,
                configuration=json.loads(version.configuration_json),
                checksum=version.checksum,
                published_by=version.published_by,
                published_at=version.published_at,
            )
        )

    async def get_version(
        self,
        tenant_id: UUID,
        agent_id: UUID,
        version: int,
    ) -> AgentVersion | None:
        result = await self._session.scalar(
            select(AgentVersionModel).where(
                AgentVersionModel.tenant_id == tenant_id,
                AgentVersionModel.agent_id == agent_id,
                AgentVersionModel.version == version,
            )
        )
        return self._to_version(result) if result else None

    async def list_versions(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> list[AgentVersion]:
        result = await self._session.scalars(
            select(AgentVersionModel)
            .where(
                AgentVersionModel.tenant_id == tenant_id,
                AgentVersionModel.agent_id == agent_id,
            )
            .order_by(AgentVersionModel.version.desc())
        )
        return [self._to_version(item) for item in result]

    async def delete_draft(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> None:
        draft = await self._session.scalar(
            select(AgentDraftModel).where(
                AgentDraftModel.tenant_id == tenant_id,
                AgentDraftModel.agent_id == agent_id,
            )
        )

        if draft is not None:
            await self._session.delete(draft)

    async def lock_agent(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> AgentDefinition | None:
        result = await self._session.scalar(
            select(AgentModel)
            .where(
                AgentModel.tenant_id == tenant_id,
                AgentModel.id == agent_id,
            )
            .with_for_update()
        )

        return self._to_agent(result) if result else None
