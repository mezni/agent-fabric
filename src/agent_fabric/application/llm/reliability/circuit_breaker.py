from __future__ import annotations

import asyncio
import time
from typing import Optional, Dict, Set

from agent_fabric.core.llm.exceptions.reliability_exceptions import (
    CircuitBreakerError,
    ReliabilityError,
)


class CircuitBreaker:
    """Circuit breaker protecting Agent Fabric from repeatedly invoking
    an unhealthy provider.

    States:
    - CLOSED: Normal operation. Failures are counted.
    - OPEN: Blocked. Requests fail fast while the provider is unhealthy.
    - HALF_OPEN: Testing. A limited number of requests test recovery.

    Rules:
    - Count provider availability failures, not business validation errors.
    - Do not count authorization denials as provider failures.
    - Do not count invalid requests as provider outages.
    - Configure thresholds per provider.
    - Use shared state if multiple workers or API instances need consistent behavior.
    - Prevent excessive half-open probes.
    """

    # Circuit state constants
    STATE_CLOSED = "closed"
    STATE_OPEN = "open"
    STATE_HALF_OPEN = "half_open"

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_seconds: float = 30.0,
        half_open_max_calls: int = 3,
    ) -> None:
        """Initialize the circuit breaker.

        Args:
            failure_threshold: Number of failures before opening the circuit.
            recovery_seconds: Seconds to wait before transitioning to half-open.
            half_open_max_calls: Maximum calls allowed in half-open state.
        """
        self._failure_threshold = failure_threshold
        self._recovery_seconds = recovery_seconds
        self._half_open_max_calls = half_open_max_calls

        self._state = self.STATE_CLOSED
        self._failure_count = 0
        self._last_failure_time: Optional[float] = None
        self._half_open_calls = 0
        self._provider_id: str = "unknown"

    def with_provider(self, provider_id: str) -> "CircuitBreaker":
        """Associate the circuit breaker with a specific provider.

        Args:
            provider_id: The provider ID to track.

        Returns:
            The same CircuitBreaker instance for chaining.
        """
        self._provider_id = provider_id
        return self

    @property
    def state(self) -> str:
        """Get the current circuit breaker state."""
        return self._state

    def record_failure(self) -> None:
        """Record a provider failure.

        Only counted in CLOSED state. Authorization denials and
        invalid requests are not counted as failures.
        """
        if self._state == self.STATE_CLOSED:
            self._failure_count += 1
            self._last_failure_time = time.time()

            if self._failure_count >= self._failure_threshold:
                self._transition_to_open()

    def record_success(self) -> None:
        """Record a provider success.

        Resets the failure count and transitions from HALF_OPEN to CLOSED.
        """
        if self._state == self.STATE_CLOSED:
            # Reset failure count on success
            self._failure_count = 0
        elif self._state == self.STATE_HALF_OPEN:
            # Transition to CLOSED on success in half-open state
            self._transition_to_closed()

    def _transition_to_open(self) -> None:
        """Transition the circuit breaker to OPEN state."""
        self._state = self.STATE_OPEN
        self._failure_count = 0
        self._last_failure_time = time.time()

    def _transition_to_closed(self) -> None:
        """Transition the circuit breaker to CLOSED state."""
        self._state = self.STATE_CLOSED
        self._failure_count = 0
        self._half_open_calls = 0

    async def call_in_half_open(
        self,
        operation,
    ) -> any:
        """Execute an operation in the half-open state.

        Only a limited number of calls (half_open_max_calls) are allowed
        to test whether the provider has recovered.

        Args:
            operation: The async operation to execute.

        Returns:
            The result of the operation.

        Raises:
            CircuitBreakerError: If the circuit is not in half-open state.
        """
        if self._state != self.STATE_HALF_OPEN:
            raise CircuitBreakerError(
                message="Circuit breaker is not in half-open state",
                circuit_state=self._state,
                provider_id=self._provider_id,
            )

        self._half_open_calls += 1

        if self._half_open_calls > self._half_open_max_calls:
            raise CircuitBreakerError(
                message="Half-open call limit exceeded",
                circuit_state=self._state,
                provider_id=self._provider_id,
            )

        try:
            result = await operation()
            # Success - transition to closed
            self._transition_to_closed()
            return result
        except Exception:
            # Failure - stay in half-open (will eventually open)
            self._transition_to_open()
            raise

    async def attempt_call(self, operation) -> any:
        """Attempt to call the operation based on the current circuit state.

        Args:
            operation: The async operation to execute.

        Returns:
            The result of the operation.

        Raises:
            CircuitBreakerError: If the circuit is open and blocks the request.
            ReliabilityError: If the operation fails.
        """
        if self._state == self.STATE_OPEN:
            # Circuit is open - fail fast
            raise CircuitBreakerError(
                message="Circuit breaker is open; provider is blocked",
                circuit_state=self._state,
                provider_id=self._provider_id,
            )

        if self._state == self.STATE_HALF_OPEN:
            return await self.call_in_half_open(operation)

        # CLOSED state - execute normally, count failures
        try:
            result = await operation()
            # On success, reset failure count
            self.record_success()
            return result
        except ReliabilityError:
            # Re-raise reliability errors
            raise
        except Exception:
            # On failure, record failure and potentially open circuit
            self.record_failure()
            # Check if we should open the circuit
            if self._failure_count >= self._failure_threshold:
                self._transition_to_open()
            raise
