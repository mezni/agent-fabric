from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from agent_fabric.core.llm.exceptions.llm_exceptions import LLMError


class ReliabilityError(LLMError):
    """Base exception for all reliability-related errors."""

    pass


@dataclass
class TimeoutError(ReliabilityError):
    """Raised when a provider operation exceeds the configured timeout.

    Attributes:
        message: Human-readable error message.
        timeout_type: The type of timeout that occurred.
        remaining_deadline: The remaining deadline in milliseconds, if applicable.
    """

    message: str
    timeout_type: str
    remaining_deadline: Optional[float] = None

    def __str__(self) -> str:
        if self.remaining_deadline is not None:
            return (
                f"TimeoutError: {self.message} (type: {self.timeout_type}, "
                f"remaining deadline: {self.remaining_deadline}ms)"
            )
        return f"TimeoutError: {self.message} (type: {self.timeout_type})"


@dataclass
class RateLimitError(ReliabilityError):
    """Raised when the rate limit is exceeded.

    Attributes:
        message: Human-readable error message.
        scope: The scope of the rate limit (e.g., "global", "tenant", "provider", "agent").
        retry_after: Optional retry-after timestamp in seconds.
    """

    message: str
    scope: str
    retry_after: Optional[float] = None

    def __str__(self) -> str:
        if self.retry_after is not None:
            return (
                f"RateLimitError: {self.message} (scope: {self.scope}, "
                f"retry after: {self.retry_after}s)"
            )
        return f"RateLimitError: {self.message} (scope: {self.scope})"


@dataclass
class CircuitBreakerError(ReliabilityError):
    """Raised when the circuit breaker is open and the request is blocked.

    Attributes:
        message: Human-readable error message.
        circuit_state: The current circuit breaker state.
        provider_id: The provider ID that is blocked.
    """

    message: str
    circuit_state: str
    provider_id: str

    def __str__(self) -> str:
        return (
            f"CircuitBreakerError: {self.message} (state: {self.circuit_state}, "
            f"provider: {self.provider_id})"
        )


@dataclass
class ConcurrencyError(ReliabilityError):
    """Raised when the concurrency limit is exceeded.

    Attributes:
        message: Human-readable error message.
        scope: The scope of the concurrency limit (e.g., "global", "tenant", "provider").
        current_count: The current number of in-flight requests.
        max_count: The maximum allowed concurrent requests.
    """

    message: str
    scope: str
    current_count: int
    max_count: int

    def __str__(self) -> str:
        return (
            f"ConcurrencyError: {self.message} (scope: {self.scope}, "
            f"current: {self.current_count}/{self.max_count})"
        )
