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
from agent_fabric.adapters.persistence.postgres.session import (
    AsyncSessionFactory,
)
from agent_fabric.application.agents.ports.agent_config_loader import (
    AgentConfigLoader,
)
from agent_fabric.application.agents.build_agent_registry_service import (
    build_agent_registry_service,
)


async def get_agent_registry_service() -> AsyncIterator:
    """FastAPI dependency that provides a fresh AgentRegistryService per request.

    Creates a new AsyncSession and a new Unit of Work per request, but does
    NOT enter the UoW itself. The service is yielded with the UoW passed
    but unentered; the service's own methods will enter it via
    ``async with self._unit_of_work:``.

    The repository uses the session owned by the UoW (no separate session
    is created).
    """
    unit_of_work = PostgresUnitOfWork()

    repository = PostgresAgentRegistryRepository(
        unit_of_work.session,
    )

    config_loader: AgentConfigLoader = YAMLJSONAgentConfigLoader(
        validator=PydanticAgentConfigValidator(),
    )

    service = build_agent_registry_service(
        unit_of_work=unit_of_work,
        repository=repository,
        validator=PydanticAgentConfigValidator(),
        config_loader=config_loader,
    )

    yield service
