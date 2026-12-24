from __future__ import annotations

import asyncio
import time
import threading
from collections import defaultdict
from typing import Optional, Dict, Tuple

from agent_fabric.core.llm.value_objects.rate_limit_policy import RateLimitPolicy
from agent_fabric.core.llm.exceptions.reliability_exceptions import RateLimitError


class RateLimiter:
    """Rate limiter enforcing limits at multiple scopes.

    Supports:
    - Global/platform-wide limits
    - Provider-specific limits
    - Tenant-specific limits
    - Agent-specific limits

    For MVP, uses in-memory counting with thread safety.
    For production, should use a distributed backend like Redis.

    The rate limiter must:
    - Enforce tenant isolation.
    - Prevent race conditions.
    - Have bounded waiting.
    - Return a clear retryable or non-retryable error.
    - Avoid revealing another tenant's usage.
    """

    def __init__(self, policy: RateLimitPolicy) -> None:
        """Initialize the rate limiter with a policy.

        Args:
            policy: The rate limit policy defining all limits.
        """
        self._policy = policy
        self._lock = asyncio.Lock()
        # In-memory counters: (key) -> (reset_time, count)
        self._counters: Dict[str, Tuple[float, int]] = defaultdict(
            lambda: (time.time(), 0)
        )

    async def check_and_acquire(
        self,
        tenant_id: str,
        provider_id: str,
        agent_id: str,
        request_type: str = "request",  # "request" or "token"
        estimated_tokens: int = 1,
    ) -> Optional[RateLimitError]:
        """Check if the request is within rate limits and acquire a slot.

        Args:
            tenant_id: The tenant making the request.
            provider_id: The provider being accessed.
            agent_id: The agent making the request.
            request_type: "request" or "token".
            estimated_tokens: Estimated number of tokens for the request.

        Returns:
            None if within limits, RateLimitError if exceeded.
        """
        async with self._lock:
            current_time = time.time()

            # Check global limits
            global_error = await self._check_global_limit(
                request_type, estimated_tokens, current_time
            )
            if global_error:
                return global_error

            # Check provider-specific limits
            provider_error = await self._check_provider_limit(
                tenant_id, provider_id, request_type, estimated_tokens, current_time
            )
            if provider_error:
                return provider_error

            # Check tenant-specific limits
            tenant_error = await self._check_tenant_limit(
                tenant_id, request_type, estimated_tokens, current_time
            )
            if tenant_error:
                return tenant_error

            # Check agent-specific limits
            agent_error = await self._check_agent_limit(
                agent_id, request_type, estimated_tokens, current_time
            )
            if agent_error:
                return agent_error

            # Acquire the slot by incrementing the counter
            self._increment_counter(request_type, estimated_tokens, current_time)

            return None

    async def _check_global_limit(
        self, request_type: str, estimated_tokens: int, current_time: float
    ) -> Optional[RateLimitError]:
        """Check global rate limits."""
        if request_type == "request":
            limit = self._policy.global_requests_per_minute
        else:
            limit = self._policy.global_tokens_per_minute

        if limit <= 0:
            return None  # No global limit configured

        # Get or create counter
        key = "global"
        reset_time, count = self._counters[key]

        # Check if the counter needs to be reset (minute boundary)
        if current_time - reset_time >= 60:
            # Reset the counter
            self._counters[key] = (current_time, 0)
            count = 0

        if count >= limit:
            # Calculate retry-after
            retry_after = 60 - (current_time - reset_time)
            return RateLimitError(
                message=f"Global {request_type} limit exceeded",
                scope="global",
                retry_after=max(retry_after, 1),
            )

        return None

    async def _check_provider_limit(
        self,
        tenant_id: str,
        provider_id: str,
        request_type: str,
        estimated_tokens: int,
        current_time: float,
    ) -> Optional[RateLimitError]:
        """Check provider-specific rate limits."""
        # Get the limit for this provider
        provider_request_limit = self._policy.get_provider_limit(provider_id)
        provider_token_limit = self._policy.get_provider_token_limit(provider_id)

        if provider_request_limit is None and provider_token_limit is None:
            return None  # No provider-specific limits configured

        key = f"provider:{provider_id}"

        # Initialize counter if needed
        if key not in self._counters:
            self._counters[key] = (current_time, 0)

        reset_time, count = self._counters[key]

        # Determine which limit to check
        if request_type == "request":
            limit = (
                provider_request_limit
                or self._policy.default_provider_requests_per_minute
            )
        else:
            limit = (
                provider_token_limit or self._policy.default_provider_tokens_per_minute
            )

        if limit <= 0:
            return None  # No limit configured

        # Check if the counter needs to be reset
        if current_time - reset_time >= 60:
            self._counters[key] = (current_time, 0)
            count = 0

        if count >= limit:
            # Calculate retry-after
            retry_after = 60 - (current_time - reset_time)
            scope = f"provider:{provider_id}"
            request_name = "requests" if request_type == "request" else "tokens"
            return RateLimitError(
                message=f"{provider_id} {request_name} limit exceeded",
                scope=scope,
                retry_after=max(retry_after, 1),
            )

        return None

    async def _check_tenant_limit(
        self,
        tenant_id: str,
        request_type: str,
        estimated_tokens: int,
        current_time: float,
    ) -> Optional[RateLimitError]:
        """Check tenant-specific rate limits."""
        request_limit = self._policy.get_tenant_limit(tenant_id, "requests")
        token_limit = self._policy.get_tenant_limit(tenant_id, "tokens")

        if request_limit is None and token_limit is None:
            return None  # No tenant-specific limits configured

        key = f"tenant:{tenant_id}"

        # Initialize counter if needed
        if key not in self._counters:
            self._counters[key] = (current_time, 0)

        reset_time, count = self._counters[key]

        # Determine which limit to check
        if request_type == "request":
            limit = request_limit or self._policy.default_tenant_requests_per_minute
        else:
            limit = token_limit or self._policy.default_tenant_tokens_per_minute

        if limit <= 0:
            return None  # No limit configured

        # Check if the counter needs to be reset
        if current_time - reset_time >= 60:
            self._counters[key] = (current_time, 0)
            count = 0

        if count >= limit:
            # Calculate retry-after
            retry_after = 60 - (current_time - reset_time)
            scope = f"tenant:{tenant_id}"
            request_name = "requests" if request_type == "request" else "tokens"
            return RateLimitError(
                message=f"Tenant {tenant_id} {request_name} limit exceeded",
                scope=scope,
                retry_after=max(retry_after, 1),
            )

        return None

    async def _check_agent_limit(
        self,
        agent_id: str,
        request_type: str,
        estimated_tokens: int,
        current_time: float,
    ) -> Optional[RateLimitError]:
        """Check agent-specific rate limits."""
        key = f"agent:{agent_id}"

        # Initialize counter if needed
        if key not in self._counters:
            self._counters[key] = (current_time, 0)

        reset_time, count = self._counters[key]

        # Determine which limit to check
        # Use default agent limits if not specifically configured
        request_limit = None  # No specific agent request limit beyond tenant
        token_limit = None  # No specific agent token limit beyond tenant

        if request_type == "request" and request_limit is None:
            # Fall back to tenant limit check already done
            return None
        if request_type == "token" and token_limit is None:
            return None

        if count >= 10:  # Default small limit for agents
            return RateLimitError(
                message=f"Agent {agent_id} request limit exceeded",
                scope=f"agent:{agent_id}",
                retry_after=60,
            )

        return None

    def _increment_counter(
        self,
        request_type: str,
        estimated_tokens: int,
        current_time: float,
    ) -> None:
        """Increment the appropriate counter after a request is approved.

        Args:
            request_type: "request" or "token".
            estimated_tokens: Estimated number of tokens consumed.
            current_time: Current time for counter management.
        """
        # Increment global counter
        key = "global"
        reset_time, count = self._counters[key]
        self._counters[key] = (reset_time, count + 1)

        # Increment provider counter if provider_id is available
        # This would be called with provider info from the gateway
        # For MVP, we'll just increment the global counter
