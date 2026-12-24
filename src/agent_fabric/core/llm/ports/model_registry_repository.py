from __future__ import annotations

from typing import Protocol, Optional

from agent_fabric.core.llm.entities.provider_definition import ProviderDefinition
from agent_fabric.core.llm.entities.model_definition import ModelDefinition
from agent_fabric.core.llm.entities.logical_model import LogicalModel
from agent_fabric.core.llm.entities.tenant_model_assignment import TenantModelAssignment
from agent_fabric.core.llm.value_objects.model_reference import ModelReference


class ModelRegistryRepository(Protocol):
    """Focused repository contract for the LLM Model Registry.

    Provides query and mutation operations for provider definitions,
    model definitions, logical model references, and tenant assignments.
    Methods do not commit transactions; the caller is responsible for
    transaction boundaries.
    """

    async def get_provider(self, provider_key: str) -> Optional[ProviderDefinition]:
        """Retrieve a provider by its stable provider_key."""
        ...

    async def get_provider_by_id(
        self, provider_id: UUID
    ) -> Optional[ProviderDefinition]:
        """Retrieve a provider by its internal ID."""
        ...

    async def save_provider(self, provider: ProviderDefinition) -> None:
        """Persist a provider definition."""
        ...

    async def list_active_providers(self) -> list[ProviderDefinition]:
        """List providers with status 'active'."""
        ...

    async def get_model(self, model_id: UUID) -> Optional[ModelDefinition]:
        """Retrieve a model definition by its internal ID."""
        ...

    async def get_model_by_key(
        self, provider_id: UUID, model_key: str
    ) -> Optional[ModelDefinition]:
        """Retrieve a model definition within a provider."""
        ...

    async def save_model(self, model: ModelDefinition) -> None:
        """Persist a model definition."""
        ...

    async def list_active_models(
        self, provider_id: UUID | None = None
    ) -> list[ModelDefinition]:
        """List models, optionally filtered by provider."""
        ...

    async def get_logical_model(self, reference: str) -> Optional[LogicalModel]:
        """Retrieve a logical model by its reference string."""
        ...

    async def save_logical_model(self, logical_model: LogicalModel) -> None:
        """Persist a logical model."""
        ...

    async def list_logical_models(self) -> list[LogicalModel]:
        """List all logical model references."""
        ...

    async def save_tenant_assignment(self, assignment: TenantModelAssignment) -> None:
        """Persist a tenant-model assignment."""
        ...

    async def get_tenant_assignment(
        self, tenant_id: UUID, logical_model_id: UUID
    ) -> Optional[TenantModelAssignment]:
        """Retrieve a tenant-model assignment."""
        ...

    async def list_tenant_available_models(self, tenant_id: UUID) -> list[LogicalModel]:
        """List logical models available to a tenant."""
        ...

    async def delete_tenant_assignment(
        self, tenant_id: UUID, logical_model_id: UUID
    ) -> None:
        """Revoke a tenant-model assignment."""
        ...
