from __future__ import annotations

from enum import StrEnum


class ModelAccessReason(StrEnum):
    """Reason codes for model access decisions.

    These codes are safe for API boundaries — they do not leak sensitive
    information about tenant identities, agent existence, or model
    configurations. Each code represents a specific authorization failure
    (or grant) reason that the gateway can use to generate a denial audit
    record and raise a ModelAccessDeniedError.

    When allowed=True, the reason_code should be PERMISSION_GRANTED,
    indicating the request passed all authorization checks.
    """

    PERMISSION_GRANTED = "permission_granted"
    MODEL_NOT_FOUND = "model_not_found"
    MODEL_NOT_ASSIGNED = "model_not_assigned"
    MODEL_DISABLED = "model_disabled"
    PROVIDER_DISABLED = "provider_disabled"
    AGENT_NOT_FOUND = "agent_not_found"
    AGENT_ARCHIVED = "agent_archived"
    AGENT_MODEL_NOT_ALLOWED = "agent_model_not_allowed"
    CAPABILITY_NOT_SUPPORTED = "capability_not_supported"
    EXECUTION_IDENTITY_DENIED = "execution_identity_denied"
    REQUEST_LIMIT_EXCEEDED = "request_limit_exceeded"
    CONTEXT_WINDOW_VIOLATION = "context_window_violation"
    OUTPUT_LIMIT_EXCEEDED = "output_limit_exceeded"
