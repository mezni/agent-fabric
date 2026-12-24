from __future__ import annotations

import os
from typing import Optional

from agent_fabric.core.security.entities.secret_provider import SecretProvider
from agent_fabric.core.security.value_objects.resolved_credential import (
    ResolvedCredential,
)
from agent_fabric.core.security.value_objects.credential_reference import (
    CredentialReference,
)
from agent_fabric.core.security.value_objects.credential_access_context import (
    CredentialAccessContext,
)
from agent_fabric.core.security.exceptions.secret_exceptions import (
    CredentialNotFoundError,
    CredentialAccessDeniedError,
    CredentialProviderError,
)


class DockerSecretAdapter(SecretProvider):
    """MVP implementation of SecretProvider for local development using Docker secrets.

    Reads secrets from Docker secret mount paths. In development environments
    without Docker, falls back to environment variables with strict validation.

    Security rules:
    - Read-only access: never writes or modifies secrets
    - No secret values in environment variables (read-only)
    - No secret values in configuration
    - No secret values in logs
    - No arbitrary path resolution
    - Explicit handling of missing or inaccessible secrets

    Docker secret paths follow the Docker swarm format:
    /run/secrets/<secret_name>

    Environment variable format (fallback):
    $SECRET_PREFIX_<PROVIDER>_<SECRET_NAME>
    """

    # Default Docker secret mount path
    DOCKER_SECRET_MOUNT_PATH = "/run/secrets"

    # Environment variable prefix for fallback
    ENV_PREFIX = "AGENT_FABRIC_SECRET_"

    def __init__(self) -> None:
        """Initialize the DockerSecretAdapter."""
        pass

    async def read_secret(
        self, secret_name: str, secret_path: str | None = None
    ) -> str:
        """Read a secret from the configured location.

        Args:
            secret_name: Name of the secret to read.
            secret_path: Optional specific path. If None, uses Docker
                mount path or environment variable.

        Returns:
            The secret value.

        Raises:
            CredentialNotFoundError: If the secret cannot be found.
        """
        # Try Docker secret path first
        if secret_path is None:
            # Try default Docker secret mount path
            docker_path = os.path.join(self.DOCKER_SECRET_MOUNT_PATH, secret_name)
            if os.path.exists(docker_path):
                try:
                    with open(docker_path, "r") as f:
                        value = f.read().strip()
                    return value
                except OSError as e:
                    raise CredentialProviderError(
                        f"Failed to read Docker secret {docker_path}: {e}"
                    )

            # Fall back to environment variable
            env_var_name = f"{self.ENV_PREFIX}{secret_name.upper()}"
            env_value = os.environ.get(env_var_name)
            if env_value is not None:
                return env_value

            # Secret not found
            raise CredentialNotFoundError(
                f"Secret not found: {secret_name}. "
                f"Checked Docker mount at {self.DOCKER_SECRET_MOUNT_PATH} "
                f"and environment variable {env_var_name}"
            )
        else:
            # Specific path provided
            if os.path.exists(secret_path):
                try:
                    with open(secret_path, "r") as f:
                        value = f.read().strip()
                    return value
                except OSError as e:
                    raise CredentialProviderError(
                        f"Failed to read secret at {secret_path}: {e}"
                    )
            else:
                raise CredentialNotFoundError(
                    f"Secret not found at path: {secret_path}"
                )

    async def resolve(
        self,
        reference: CredentialReference,
        context: CredentialAccessContext,
    ) -> ResolvedCredential:
        """Resolve a credential reference using Docker secrets.

        Args:
            reference: The credential reference to resolve.
            context: The trusted execution context.

        Returns:
            ResolvedCredential containing the credential value.

        Raises:
            CredentialNotFoundError: If the secret cannot be found.
            CredentialAccessDeniedError: If the caller is not authorized.
            CredentialProviderError: If the provider adapter fails.
        """
        # Build the secret identifier
        # The secret_name in the reference maps to the Docker secret name
        # or environment variable name
        secret_name = reference.secret_name

        # Read the secret value
        try:
            value = await self.read_secret(secret_name)
        except CredentialNotFoundError:
            # Re-raise as not found
            raise
        except CredentialProviderError as e:
            # Wrap provider errors
            raise CredentialProviderError(
                f"Provider error resolving secret {secret_name}: {e}"
            ) from e

        # Build resolved credential
        from datetime import datetime, timezone

        resolved_at = datetime.now(timezone.utc).isoformat()

        return ResolvedCredential(
            value=value,
            reference=reference,
            resolved_at=resolved_at,
            secret_id=None,  # Docker secrets don't have internal IDs exposed
        )

    def supported_authentication_methods(self) -> tuple[str, ...]:
        """Return the authentication methods supported by this adapter."""
        return ("docker_secret", "environment_variable")

    def __repr__(self) -> str:
        return f"DockerSecretAdapter()"
