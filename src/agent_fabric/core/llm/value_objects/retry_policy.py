from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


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
    - Avoid stacking retries from the SDK, adapter and gateway.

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
        - Do not retry invalid requests
        - Do not retry provider authentication failures
        - Only retry for transient errors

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
            for keyword in ["credential", "authentication.failed"]
        ):
            return False

        # Only retry for transient errors (connection issues, server errors)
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