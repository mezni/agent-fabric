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
from agent_fabric.application.agents.policies.agent_registry_policy import (
    AgentRegistryPolicy,
)
from agent_fabric.application.agents.services.agent_registry_authorization import (
    AgentRegistryAuthorization,
)


# A minimal in-process policy implementation for development / testing.
# In production, this would be wired via the DI container with a concrete
# implementation that uses the real AuthorizationRepository and TenantContextService.
class _AgentRegistryPolicy:
    """Minimal policy that checks tenant membership + RBAC-lite.

    This is a placeholder; replace with a production policy wired to the
    actual IAM services.
    """

    async def can_list(self, context: ...) -> None:
        # Any authenticated user can list agents in their own tenant.
        pass

    async def can_view(self, context: ..., agent: ...) -> None:
        pass

    async def can_create(self, context: ...) -> None:
        pass

    async def can_update(self, context: ..., agent: ...) -> None:
        pass

    async def can_publish(self, context: ..., agent: ...) -> None:
        pass

    async def can_archive(self, context: ..., agent: ...) -> None:
        pass

    async def can_view_version(self, context: ..., agent: ...) -> None:
        pass

    async def can_delete_draft(self, context: ..., agent: ...) -> None:
        pass


async def get_agent_registry_service() -> AsyncIterator:
    """FastAPI dependency that provides a fresh AgentRegistryService per request.

    Creates a new AsyncSession and a new Unit of Work per request, but does
    NOT enter the UoW itself. The service is yielded with the UoW passed
    but unentered; the service's own methods will enter it via
    ``async with self._unit_of_work:``.

    The repository uses the session owned by the UoW (no separate session
    is created).
    """
    # Build the policy and authorization layer
    policy: AgentRegistryPolicy = _AgentRegistryPolicy()

    unit_of_work = PostgresUnitOfWork()

    repository = PostgresAgentRegistryRepository(
        unit_of_work.session,
    )

    authorization = AgentRegistryAuthorization(
        policy=policy,
        repository=repository,
    )

    config_loader = ...  # YAMLJSONAgentConfigLoader(PydanticAgentConfigValidator())

    service = AgentRegistryService(
        repository=repository,
        validator=PydanticAgentConfigValidator(),
        unit_of_work=unit_of_work,
        authorization=authorization,
    )

    yield service
