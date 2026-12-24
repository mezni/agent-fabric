from __future__ import annotations

import asyncio
import time
from typing import Optional

from agent_fabric.core.llm.value_objects.timeout_policy import TimeoutPolicy
from agent_fabric.core.llm.value_objects.retry_policy import RetryPolicy
from agent_fabric.core.llm.exceptions.reliability_exceptions import (
    TimeoutError as ReliabilityTimeoutError,
)


class DeadlineManager:
    """Manages timeout boundaries for LLM operations.

    Tracks the total deadline and ensures that all operations
    (model resolution, authorization, credential resolution,
    rate-limit waiting, provider attempts, and retry delays)
    fit within the total deadline.

    Rules:
    - The total gateway deadline must include all components.
    - A retry must never exceed the remaining gateway deadline.
    - Cancellation must be propagated correctly.
    - Must distinguish a provider timeout from caller cancellation.
    """

    def __init__(self, timeout_policy: TimeoutPolicy) -> None:
        """Initialize the deadline manager with a timeout policy.

        Args:
            timeout_policy: The timeout policy defining all timeout boundaries.
        """
        self._timeout_policy = timeout_policy
        self._start_time: Optional[float] = None
        self._deadline: Optional[float] = None

    async def start(self) -> None:
        """Start the deadline timer."""
        self._start_time = time.monotonic()
        self._deadline = self._start_time + self._timeout_policy.total_seconds

    def get_remaining_deadline(self) -> float:
        """Get the remaining deadline in seconds.

        Returns:
            The remaining time in seconds. May be negative if the
            deadline has passed.
        """
        if self._start_time is None:
            return self._timeout_policy.total_seconds

        elapsed = time.monotonic() - self._start_time
        remaining = self._deadline - time.monotonic()
        return max(0, remaining)

    def check_deadline(self, message: str = "") -> None:
        """Check if the deadline has been exceeded.

        Raises:
            ReliabilityTimeoutError: If the deadline has been exceeded.
        """
        remaining = self.get_remaining_deadline()
        if remaining <= 0:
            raise ReliabilityTimeoutError(
                message=f"Deadline exceeded: {message}",
                timeout_type="gateway_deadline",
                remaining_deadline=0,
            )

    async def wait_with_deadline(
        self,
        operation,
        operation_name: str,
    ) -> any:
        """Execute an operation within the deadline.

        Args:
            operation: An async function to execute.
            operation_name: Name of the operation for error messages.

        Returns:
            The result of the operation.

        Raises:
            ReliabilityTimeoutError: If the operation exceeds the deadline.
        """
        try:
            return await asyncio.wait_for(
                operation(),
                timeout=self.get_remaining_deadline(),
            )
        except asyncio.TimeoutError:
            raise ReliabilityTimeoutError(
                message=f"Operation timed out: {operation_name}",
                timeout_type="gateway_deadline",
            )
