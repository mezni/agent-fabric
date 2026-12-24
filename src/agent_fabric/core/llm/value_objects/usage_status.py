from __future__ import annotations

from enum import StrEnum


class UsageStatus(StrEnum):
    """Status of an LLM usage record."""

    SUCCEEDED = "succeeded"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    CANCELLED = "cancelled"
    USAGE_UNAVAILABLE = "usage_unavailable"
