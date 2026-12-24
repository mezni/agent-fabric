from __future__ import annotations

import asyncio
import time
from typing import Optional, Callable

from agent_fabric.core.llm.value_objects.retry_policy import RetryPolicy
from agent_fabric.core.llm.exceptions.reliability_exceptions import (
    ReliabilityError,
)


class RetryExecutor:
    """Executes operations with retry logic based on a retry policy.

    Rules:
    - Maximum attempts include the initial request.
    - Exponential backoff with jitter.
    - Respect deadline remaining.
    - Do not retry caller cancellation.
    - Do not retry authorization failures.
    - Do not retry provider authentication failures.
    - Do not retry invalid requests.

    The retry executor works with the DeadlineManager to ensure
    retries never exceed the remaining deadline.
    """

    def __init__(self, retry_policy: RetryPolicy) -> None:
        """Initialize the retry executor with a retry policy.

        Args:
            retry_policy: The retry policy defining retry behavior.
        """
        self._retry_policy = retry_policy

    async def execute(
        self,
        operation: Callable[[], asyncio.Future],
        deadline_manager: "DeadlineManager",
        operation_name: str = "operation",
    ) -> any:
        """Execute an operation with retry logic.

        Args:
            operation: An async callable that returns a Future.
            deadline_manager: The deadline manager to check remaining deadlines.
            operation_name: Name of the operation for error messages.

        Returns:
            The result of the successful operation.

        Raises:
            ReliabilityError: If all attempts fail or the deadline is exceeded.
        """
        last_exception: Optional[ReliabilityError] = None

        for attempt in range(1, self._retry_policy.max_attempts + 1):
            # Check if we have deadline remaining
            deadline_manager.check_deadline(f"{operation_name} attempt {attempt}")

            try:
                # Execute the operation
                result = await asyncio.wait_for(
                    operation(),
                    timeout=deadline_manager.get_remaining_deadline(),
                )

                # Success - return the result
                return result

            except asyncio.TimeoutError:
                # Record the timeout and potentially retry
                last_exception = ReliabilityTimeoutError(
                    message=f"Operation timed out: {operation_name}",
                    timeout_type="operation_timeout",
                )
                # Check if we should retry based on policy
                if not self._retry_policy.should_retry(
                    attempt,
                    last_exception,
                    deadline_manager.get_remaining_deadline() * 1000,  # convert to ms
                ):
                    break  # No more retries

                # Calculate backoff delay
                delay = self._retry_policy.calculate_delay(attempt)
                remaining_deadline = deadline_manager.get_remaining_deadline()

                # Check if we have enough deadline for the retry delay
                if delay > remaining_deadline:
                    # Not enough deadline for the retry, give up
                    break

                # Wait before the next retry
                await asyncio.sleep(min(delay / 1000, remaining_deadline))

            except ReliabilityError:
                # Non-retryable reliability error, re-raise
                raise
            except Exception as exc:
                # Wrap non-reliability exceptions
                last_exception = ReliabilityError(
                    message=f"Unexpected error: {exc}",
                    timeout_type="unknown",
                )

                # Check if we should retry based on policy
                if not self._retry_policy.should_retry(
                    attempt,
                    exc,
                    deadline_manager.get_remaining_deadline() * 1000,  # convert to ms
                ):
                    break  # No more retries

                # Calculate backoff delay
                delay = self._retry_policy.calculate_delay(attempt)
                remaining_deadline = deadline_manager.get_remaining_deadline()

                # Check if we have enough deadline for the retry delay
                if delay > remaining_deadline:
                    # Not enough deadline for the retry, give up
                    break

                # Wait before the next retry
                await asyncio.sleep(min(delay / 1000, remaining_deadline))

        # All attempts exhausted
        if last_exception is not None:
            raise last_exception
        else:
            # Should not happen, but raise a generic error
            raise ReliabilityError(
                message=f"All {self._retry_policy.max_attempts} attempts failed: {operation_name}"
            )
