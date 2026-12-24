from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TimeoutPolicy:
    """Timeout policy for provider calls.

    Defines timeout boundaries at different layers of the call chain.

    Attributes:
        total_seconds: Maximum total time for the entire LLM operation
            (including model resolution, authorization, credential resolution,
            rate-limit waiting, provider attempts, and retry delays).
        connect_seconds: Maximum time to establish a connection to the provider.
        read_seconds: Maximum time to wait for a provider response.
        provider_seconds: Maximum time for one provider attempt (including retries).
    """

    total_seconds: float = 90.0
    connect_seconds: float = 10.0
    read_seconds: float = 60.0
    provider_seconds: float = 60.0

    def __post_init__(self) -> None:
        """Validate timeout policy values."""
        if self.total_seconds <= 0:
            raise ValueError("total_seconds must be positive")
        if self.connect_seconds < 0:
            raise ValueError("connect_seconds must be non-negative")
        if self.read_seconds < 0:
            raise ValueError("read_seconds must be non-negative")
        if self.provider_seconds < 0:
            raise ValueError("provider_seconds must be non-negative")
        # The total timeout must be the largest
        if self.total_seconds < self.provider_seconds:
            raise ValueError(
                "total_seconds must be >= provider_seconds"
            )


@dataclass
class RetryPolicy:
    """Retry policy for transient provider failures.

    Rules:
    - Maximum attempts include the initial request.
    - Exponential backoff with jitter.
    - Respect Retry-After when supplied and valid.
    - Never retry beyond the execution deadline.
    - Do not retry caller cancellation.
    - Do not retry authorization failures.
    - Do not retry provider authentication failures.

    Rules:
    - Maximum attempts include the initial request.
    - Respect Retry-After when supplied and valid.
    - Never retry beyond the execution deadline.
    - Do not retry caller cancellation.
    - Do not retry authorization failures.
    - Do not retry provider authentication failures.
    - Avoid stacking retries from the SDK, adapter and gateway.
    """

    max_attempts: int = 3
    """Maximum number of attempts (including the initial request)."""

    initial_backoff_ms: float = 500.0
    """Initial backoff delay in milliseconds before the first retry."""

    max_backoff_ms: float = 5000.0
    """Maximum backoff delay in milliseconds."""

    jitter: bool = True
    """Whether to apply random jitter to prevent synchronized retries."""

    def calculate_delay(self, attempt: int) -> float:
        """Calculate the backoff delay for the given attempt number.

        Args:
            attempt: The attempt number (1-indexed, where 1 means
                the initial request, 2 means first retry, etc.

        Returns:
            The delay in milliseconds to wait before this attempt.
            Returns 0 for attempt 1 (no delay for the initial request).
        """
        if attempt < 1:
            raise ValueError("attempt must be >= 1")

        if attempt == 1:
            return 0.0  # No delay for initial request

        # Exponential backoff: initialDelay * 2^(n-1)
        # where n is the retry number (attempt - 1)
        delay = self.initial_backoff_ms * (2 ** (attempt - 2))

        # Cap at max_backoff_ms
        delay = min(delay, self.max_backoff_ms)

        # Apply jitter if enabled
        if self.jitter:
            import random
            # Add +/- 25% jitter
            jitter_factor = random.uniform(0.75, 1.25)
            delay *= jitter_factor

        return delay

    def should_retry(
        self,
        attempt: int,
        exc: Exception,
        deadline_remaining_ms: float,
    ) -> bool:
        """Determine whether to retry based on the exception and remaining deadline.

        Rules:
        - Do not retry beyond max_attempts
        - Do not retry if deadline_remaining_ms <= 0
        - Do not retry authorization failures
        - Do not retry provider authentication failures
        - Do not retry invalid requests
        - Respect Retry-After header guidance (not implemented in this simple version)

        Args:
            attempt: Current attempt number (1-indexed)
            exc: The exception that was raised
            deadline_remaining_ms: Remaining deadline in milliseconds

        Returns:
            True if the request should be retried, False otherwise
        """
        # Check maximum attempts
        if attempt > self.max_attempts:
            return False

        # Check if deadline is expired
        if deadline_remaining_ms <= 0:
            return False

        # Do not retry certain error types
        error_msg = str(exc).lower()

        # Do not retry authentication failures
        if any(
            keyword in error_msg
            for keyword in ["authentication", "invalid.api.key", "unauthorized"]
        ):
            return False

        # Do not retry invalid requests
        if any(
            keyword in error_msg
            for keyword in ["invalid.request", "bad.request", "validation"]
        ):
            return False

        # Do not retry authorization denials
        if any(
            keyword in error_msg
            for keyword in ["authorization", "not.authorized", "forbidden"]
        ):
            return False

        # Do not retry provider authentication failures
        if any(
            keyword in error_msg
            for keyword in ["provider.authentication", "credential", "authentication.failed"]
        ):
            return False

        # Only retry for transient errors (connection issues, timeouts, server errors)
        transient_keywords = [
            "connection",
            "timeout",
            "reset",
            "500",
            "502",
            "503",
            "504",
            "service.unavailable",
        ]

        is_transient = any(
            keyword in error_msg for keyword in transient_keywords
        )

        return is_transient


@dataclass
class RateLimitPolicy:
    """Rate limit policy for provider calls.

    Supports multiple scopes:
    - Global/platform-wide limits
    - Provider-specific limits
    - Tenant-specific limits
    - Agent-specific limits

    For MVP, supports in-memory counting with documentation for
    distributed backends (Redis).

    Rules:
    - Enforce tenant isolation.
    - Prevent race conditions.
    - Have bounded waiting.
    - Return a clear retryable or non-retryable error.
    - Avoid revealing another tenant's usage.
    """

    # Global/platform limits
    global_requests_per_minute: int = 1000
    global_tokens_per_minute: int = 100000

    # Per-provider limits (keyed by provider_id)
    provider_requests_per_minute: dict[str, int] = field(default_factory=dict)
    provider_tokens_per_minute: dict[str, int] = field(default_factory=dict)

    # Per-tenant limits (keyed by tenant_id)
    tenant_requests_per_minute: dict[str, int] = field(default_factory=dict)
    tenant_tokens_per_minute: dict[str, int] = field(default_factory=dict)

    # Per-agent limits (keyed by agent_id)
    agent_requests_per_minute: dict[str, int] = field(default_factory=dict)
    agent_tokens_per_minute: dict[str, int] = field(default_factory=dict)

    # Default values if not configured
    default_provider_requests_per_minute: int = 60
    default_provider_tokens_per_minute: int = 10000

    default_tenant_requests_per_minute: int = 10
    default_tenant_tokens_per_minute: int = 1000

    def get_provider_limit(
        self, provider_id: str, default: int | None = None
    ) -> int | None:
        """Get the requests-per-minute limit for a specific provider."""
        return self.provider_requests_per_minute.get(
            provider_id, default
        )

    def get_provider_token_limit(
        self, provider_id: str, default: int | None = None
    ) -> int | None:
        """Get the tokens-per-minute limit for a specific provider."""
        return self.provider_tokens_per_minute.get(
            provider_id, default
        )

    def get_tenant_limit(
        self, tenant_id: str, direction: str = "requests",
        default: int | None = None,
    ) -> int | None:
        """Get the rate limit for a specific tenant.

        Args:
            tenant_id: The tenant ID.
            direction: "requests" or "tokens".
            default: Default value if not configured.

        Returns:
            The limit value, or default if not configured.
        """
        if direction == "requests":
            return self.tenant_requests_per_minute.get(tenant_id, default)
        elif direction == "tokens":
            return self.tenant_tokens_per_minute.get(tenant_id, default)
        return default