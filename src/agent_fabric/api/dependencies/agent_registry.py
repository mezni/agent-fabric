from collections.abc import AsyncIterator

from agent_fabric.adapters.agents.validation.validator import (
    PydanticAgentConfigValidator,
)
from agent_fabric.adapters.persistence.postgres.repositories.agent_registry_repository import (
    PostgresAgentRegistryRepository,
)
from agent_fabric.application.agents.services.agent_registry_service import (
    AgentRegistryService,
)
from agent_fabric.adapters.persistence.postgres.unit_of_work import (
    PostgresUnitOfWork,
)


async def get_agent_registry_service() -> AsyncIterator[AgentRegistryService]:
    unit_of_work = PostgresUnitOfWork()

    repository = PostgresAgentRegistryRepository(
        unit_of_work.session,
    )

    yield AgentRegistryService(
        repository=repository,
        validator=PydanticAgentConfigValidator(),
        unit_of_work=unit_of_work,
    )
