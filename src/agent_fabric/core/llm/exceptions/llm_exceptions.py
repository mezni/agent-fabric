"""Provider-independent LLM exception hierarchy."""


class LLMError(Exception):
    """Base exception for all LLM-related errors."""

    pass


class LLMValidationError(LLMError):
    """Raised when the request or parameters fail validation."""

    pass


class ModelNotFoundError(LLMError):
    """Raised when the requested model is not registered or available."""

    pass


class ModelNotAuthorizedError(LLMError):
    """Raised when the agent/tenant is not authorized to use the model."""

    pass


class ModelCapabilityError(LLMError):
    """Raised when the model does not support the requested capability."""

    pass


class ProviderUnavailableError(LLMError):
    """Raised when the provider service is temporarily unavailable."""

    pass


class ProviderTimeoutError(ProviderUnavailableError):
    """Raised when the provider request times out."""

    pass


class ProviderRateLimitError(LLMError):
    """Raised when the provider rate limit is exceeded."""

    pass


class ProviderAuthenticationError(LLMError):
    """Raised when provider credentials are invalid or missing."""

    pass


class ProviderResponseError(LLMError):
    """Raised when the provider returns an unexpected or erroneous response."""

    pass


class LLMQuotaExceededError(LLMError):
    """Raised when the user/project quota for the provider is exhausted."""

    pass


class ModelAccessDeniedError(LLMError):
    """Raised when model access is denied by the access policy.

    This exception is raised by the LLM gateway when the
    ModelAccessDecision.allowed is False. The reason_code in the
    decision provides a safe, non-disclosing explanation for the denial.
    """

    def __init__(self, reason_code: str) -> None:
        self.reason_code = reason_code
        super().__init__(f"Model access denied: {reason_code}")
