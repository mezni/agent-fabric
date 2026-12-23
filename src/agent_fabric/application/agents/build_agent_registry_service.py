from collections.abc import AsyncIterator

from agent_fabric.adapters.agents.loading.yaml_json_agent_config_loader import (
    YAMLJSONAgentConfigLoader,
)
from agent_fabric.adapters.agents.validation.validator import (
    PydanticAgentConfigValidator,
)
from agent_fabric.application.agents.ports.agent_config_loader import (
    AgentConfigLoader,
)
from agent_fabric.application.agents.ports.agent_config_validator import (
    AgentConfigValidator,
)
from agent_fabric.application.agents.ports.agent_registry_repository import (
    AgentRegistryRepository,
)
from agent_fabric.application.agents.services.agent_registry_service import (
    AgentRegistryService,
)
from agent_fabric.core.ports.unit_of_work import UnitOfWork


def build_agent_registry_service(
    unit_of_work: UnitOfWork,
    repository: AgentRegistryRepository,
    validator: AgentConfigValidator,
    config_loader: AgentConfigLoader,
) -> AgentRegistryService:
    """Assemble the AgentRegistryService with given dependencies.

    This is an assembly function that takes already-constructed dependencies
    and returns a configured AgentRegistryService. The caller (dependency)
    is responsible for creating fresh UoW and repository per request.
    """
    return AgentRegistryService(
        repository=repository,
        validator=validator,
        unit_of_work=unit_of_work,
    )
