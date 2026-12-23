from typing import Protocol
from uuid import UUID

from agent_fabric.core.agents.entities.agent_definition import AgentDefinition
from agent_fabric.core.agents.entities.agent_draft import AgentDraft
from agent_fabric.core.agents.entities.agent_version import AgentVersion


class AgentRegistryRepository(Protocol):
    async def add_agent(self, agent: AgentDefinition) -> None: ...

    async def get_agent(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> AgentDefinition | None: ...

    async def get_agent_by_slug(
        self,
        tenant_id: UUID,
        slug: str,
    ) -> AgentDefinition | None: ...

    async def list_agents(
        self,
        tenant_id: UUID,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[AgentDefinition]: ...

    async def save_agent(self, agent: AgentDefinition) -> None: ...

    async def get_draft(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> AgentDraft | None: ...

    async def add_draft(self, draft: AgentDraft) -> None: ...

    async def save_draft(
        self,
        draft: AgentDraft,
        *,
        expected_revision: int,
    ) -> None: ...

    async def get_next_version_number(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> int: ...

    async def add_version(self, version: AgentVersion) -> None: ...

    async def get_version(
        self,
        tenant_id: UUID,
        agent_id: UUID,
        version: int,
    ) -> AgentVersion | None: ...

    async def list_versions(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> list[AgentVersion]: ...

    async def delete_draft(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> None: ...

    async def lock_agent(
        self,
        tenant_id: UUID,
        agent_id: UUID,
    ) -> AgentDefinition | None: ...
