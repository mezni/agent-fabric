from typing import Protocol

from agent_fabric.core.ports.unit_of_work import UnitOfWork


class AgentRegistryUnitOfWorkFactory(Protocol):
    """Factory that creates a fresh Unit of Work for each application operation.

    Ensures a new SQLAlchemy Unit of Work and its session are created for
    each request, preventing transaction leakage across calls.
    """

    def create(self) -> UnitOfWork: ...
