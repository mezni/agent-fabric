from typing import Dict

from agent_fabric.core.llm.exceptions.llm_exceptions import ProviderUnavailableError
from agent_fabric.core.llm.ports.llm_provider import LLMProvider


class ProviderRegistry:
    """Maps provider identifiers to registered LLM provider adapters.

    Registration happens during application composition, not through
    agent-controlled requests. Agents cannot register or unregister
    providers at runtime.

    Provider IDs are trusted identifiers — the registry does not validate
    them beyond existence checks. The actual security (credential validation,
    capability matching) is enforced by the access policy and model resolver.
    """

    def __init__(self) -> None:
        self._providers: Dict[str, LLMProvider] = {}

    def register(self, provider: LLMProvider) -> None:
        """Register a provider adapter.

        Args:
            provider: The provider adapter instance. Must have a
                `provider_id` property that uniquely identifies it.

        Raises:
            ValueError: If a provider with the same `provider_id` is already
                registered.
        """
        provider_id = provider.provider_id
        if provider_id in self._providers:
            raise ValueError("Provider already registered")
        self._providers[provider_id] = provider

    def get(self, provider_id: str) -> LLMProvider:
        """Retrieve a registered provider by its identifier.

        Args:
            provider_id: The provider identifier returned by
                `Provider.provider_id`.

        Returns:
            The registered provider adapter.

        Raises:
            ProviderUnavailableError: If no provider is registered with
                the given identifier.
        """
        try:
            return self._providers[provider_id]
        except KeyError:
            raise ProviderUnavailableError(
                "Configured provider is unavailable"
            )

    def list_providers(self) -> list[str]:
        """Return a list of registered provider IDs (read-only view).

        This method is safe to call from application code without risk of
        registry mutation.
        """
        return list(self._providers.keys())
