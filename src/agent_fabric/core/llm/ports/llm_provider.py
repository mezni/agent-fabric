from __future__ import annotations

from typing import Protocol


class ProviderHealth:
    """Provider-independent health status result.

    Exposes only safe diagnostic information — no credentials, connection
    details, or provider-internal state.
    """

    def __init__(
        self,
        status: str,
        latency_ms: float | None = None,
        diagnostic_code: str | None = None,
        timestamp: str | None = None,
    ) -> None:
        self.status = status
        self.latency_ms = latency_ms
        self.diagnostic_code = diagnostic_code
        self.timestamp = timestamp


class LLMProvider(Protocol):
    """Provider-independent LLM gateway port.

    The adapter implements this protocol to translate between the canonical
    request/response model and the provider's native API.
    """

    @property
    def provider_id(self) -> str:
        """Unique provider identifier (e.g. "openai", "anthropic", "local")."""
        ...

    async def generate(self, request) -> "LLMResponse":
        """Execute a canonical LLM request against this provider.

        The gateway has already performed authorization and resolved the
        model. This method must not perform its own authorization checks.
        """
        ...

    async def health_check(self) -> ProviderHealth:
        """Check provider availability and basic liveness.

        Returns a ProviderHealth result with status, optional latency,
        a safe diagnostic code, and a check timestamp.

        Must not expose credentials, connection details, or provider-internal
        state.
        """
        ...
