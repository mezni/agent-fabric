from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CredentialReference:
    """Provider-independent credential reference.

    A credential reference identifies a secret without containing the
    secret value itself. It uses a structured format that the Credential
    Resolver translates into an actual credential using the configured
    SecretProvider adapter.

    The reference must not contain secret values, API keys, tokens, or
    any sensitive data. Only the platform administrator controls provider
    configuration and credential references.

    Attributes:
        provider: The provider identifier (e.g., "openai", "azure_openai",
            "anthropic", "local").
        secret_name: The name/key of the secret as configured in the
            secret management system.
        version: Optional secret version. If None, the default/latest
            version is used.
    """

    provider: str
    secret_name: str
    version: str | None = None

    def __post_init__(self) -> None:
        """Validate the credential reference."""
        if not self.provider:
            raise ValueError("provider must not be empty")
        if not self.secret_name:
            raise ValueError("secret_name must not be empty")
        # Validate provider format - typically a known provider type
        # We validate it's a non-empty string without dangerous characters
        if not isinstance(self.provider, str):
            raise TypeError("provider must be a string")
        if not isinstance(self.secret_name, str):
            raise TypeError("secret_name must be a string")
        # Reject path traversal or URL-like references
        if "/" in self.provider or "\\" in self.provider:
            raise ValueError("provider must not contain path separators")
        if ":" in self.provider and not self.provider.startswith("https://"):
            # Allow scheme-like prefixes only if they're valid provider types
            raise ValueError("provider contains invalid scheme")
        # Validate secret_name doesn't contain dangerous patterns
        if ".." in self.secret_name:
            raise ValueError("secret_name must not contain path traversal")
        if self.secret_name.startswith("/"):
            raise ValueError("secret_name must not start with '/'")
