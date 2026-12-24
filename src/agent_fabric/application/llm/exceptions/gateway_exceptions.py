"""Provider-independent gateway exceptions.

These exceptions are raised by the LLM gateway and translated into
controlled API or workflow errors by the application layer. They must not
expose provider-internal details or sensitive credentials to end users.
"""


class GatewayError(Exception):
    """Base exception for all gateway-related errors."""

    pass


class ModelNotFoundError(GatewayError):
    """Raised when the logical model cannot be resolved or is not accessible."""

    pass


class ModelNotAuthorizedError(GatewayError):
    """Raised when the agent/tenant is not permitted to use the requested model."""

    pass


class ModelCapabilityError(GatewayError):
    """Raised when the requested model does not support a required capability."""

    pass


class ProviderUnavailableError(GatewayError):
    """Raised when the configured provider is unavailable or not registered."""

    pass


class ProviderTimeoutError(GatewayError):
    """Raised when the provider request times out."""

    pass


class ProviderRateLimitError(GatewayError):
    """Raised when the provider rate limit is exceeded."""

    pass


class ProviderAuthenticationError(GatewayError):
    """Raised when the provider authentication fails (e.g. invalid API key)."""

    pass


class ProviderResponseError(GatewayError):
    """Raised when the provider returns an unexpected or invalid response."""

    pass


class LLMQuotaExceededError(GatewayError):
    """Raised when the user/project quota for the provider is exhausted."""

    pass


class LLMValidationError(GatewayError):
    """Raised when the request or response fails canonical validation."""

    pass
