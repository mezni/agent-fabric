from __future__ import annotations

from typing import Optional

from agent_fabric.core.llm.exceptions.llm_exceptions import (
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    ProviderResponseError,
)
from agent_fabric.core.llm.ports.llm_provider import ProviderHealth


class OpenAIErrorMapper:
    """Maps OpenAI API errors to the canonical exception hierarchy.

    Requirements:
    - Sanitize error messages
    - Never include authorization headers or credentials
    - Preserve safe provider error codes
    - Distinguish retryable from non-retryable failures
    - Do not implement blind retries here; that belongs to 05.8

    Exception mapping:
    - Invalid API key -> ProviderAuthenticationError
    - Rate limit -> ProviderRateLimitError
    - Request timeout -> ProviderTimeoutError
    - Provider unavailable -> ProviderUnavailableError
    - Invalid request -> ProviderResponseError or validation error
    - Unexpected response -> ProviderResponseError
    """

    # Map of OpenAI HTTP status codes to exception types
    STATUS_CODE_MAP = {
        401: ProviderAuthenticationError,  # Invalid/API key
        429: ProviderRateLimitError,  # Rate limit
        408: ProviderTimeoutError,  # Request timeout
        500: ProviderUnavailableError,  # Server error
        502: ProviderUnavailableError,  # Bad gateway
        503: ProviderUnavailableError,  # Service unavailable
    }

    # Map of OpenAI error types to exception types
    ERROR_TYPE_MAP = {
        "invalid_api_key": ProviderAuthenticationError,
        "rate_limit_error": ProviderRateLimitError,
        "timeout": ProviderTimeoutError,
        "service_unavailable": ProviderUnavailableError,
        "context_length_exceeded": ProviderResponseError,
        "invalid_request_error": ProviderResponseError,
    }

    @classmethod
    def map(cls, exc: Exception) -> Exception:
        """Map an OpenAI SDK exception to a canonical exception.

        Args:
            exc: The exception raised by the OpenAI SDK or API call

        Returns:
            A canonical LLM exception appropriate for the error condition
        """
        exc_type = type(exc).__name__.lower()
        exc_msg = str(exc).lower()

        # First, try to map by error type in the message
        for error_type, exception_class in cls.ERROR_TYPE_MAP.items():
            if error_type in exc_msg:
                return exception_class(str(exc))

        # Try to map by HTTP status code if we have that info
        # (Would need status code from the original API call)

        # Default: check if it's already a known exception type
        if isinstance(
            exc,
            (
                ProviderAuthenticationError,
                ProviderRateLimitError,
                ProviderTimeoutError,
                ProviderUnavailableError,
                ProviderResponseError,
            ),
        ):
            return exc

        # Map by generic exception type based on message content
        if "api_key" in exc_msg or "authentication" in exc_msg:
            return ProviderAuthenticationError(str(exc))
        if "rate" in exc_msg and "limit" in exc_msg:
            return ProviderRateLimitError(str(exc))
        if "timeout" in exc_msg:
            return ProviderTimeoutError(str(exc))
        if "unavailable" in exc_msg or "server" in exc_msg:
            return ProviderUnavailableError(str(exc))

        # Default: return as ProviderResponseError
        return ProviderResponseError(str(exc))

    @classmethod
    def map_from_status_code(
        cls,
        status_code: int,
        exc_message: str,
    ) -> Exception:
        """Map an OpenAI API error using HTTP status code and message.

        Args:
            status_code: The HTTP status code from the API response
            exc_message: The error message from the API

        Returns:
            A canonical LLM exception appropriate for the error condition
        """
        # Try status code mapping first
        if status_code in cls.STATUS_CODE_MAP:
            exc_class = cls.STATUS_CODE_MAP[status_code]
            return exc_class(exc_message)

        # Fall back to error type mapping
        exc = cls.map(Exception(exc_message))
        return exc
