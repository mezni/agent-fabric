from __future__ import annotations

from typing import Protocol

from agent_fabric.core.llm.value_objects.model_reference import ModelReference


class ResolvedModel:
    """Result of resolving a logical model reference through trusted configuration.

    Contains the internal representation needed by the gateway and provider
    adapters. Does not expose secret values or credential references.
    """

    def __init__(
        self,
        *,
        logical_reference: str,
        model_id: str,
        provider_id: str,
        provider_model_name: str,
        capabilities: tuple[str, ...],
        context_window: int,
        max_output_tokens: int,
        adapter_id: str,
    ) -> None:
        self.logical_reference = logical_reference
        self.model_id = model_id
        self.provider_id = provider_id
        self.provider_model_name = provider_model_name
        self.capabilities = capabilities
        self.context_window = context_window
        self.max_output_tokens = max_output_tokens
        self.adapter_id = adapter_id


class ModelResolver(Protocol):
    """Port for resolving a logical model reference through trusted configuration.

    The gateway uses this port to map a logical model name (e.g. "gpt-4",
    "code-review-standard") to a concrete provider and model identifier.
    """

    async def resolve(
        self,
        *,
        tenant_id: str,
        model_reference: str,
    ) -> ResolvedModel:
        """Resolve a logical model reference.

        Args:
            tenant_id: The tenant making the request (for policy enforcement).
            model_reference: The logical model name (e.g. "gpt-4", "local-embedding").

        Returns:
            ResolvedModel containing the internal model identifier, provider,
            and capabilities.

        Raises:
            ModelNotFoundError: If the logical model is not registered or
                accessible to the tenant.
        """
        ...
