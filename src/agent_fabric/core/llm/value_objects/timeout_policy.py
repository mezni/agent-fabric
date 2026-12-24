from __future__ import annotations

from dataclasses import dataclass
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
    """Maximum total time for the entire LLM operation in seconds."""

    connect_seconds: float = 10.0
    """Maximum time to establish a connection to the provider in seconds."""

    read_seconds: float = 60.0
    """Maximum time to wait for a provider response in seconds."""

    provider_seconds: float = 60.0
    """Maximum time for one provider attempt (including retries) in seconds."""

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