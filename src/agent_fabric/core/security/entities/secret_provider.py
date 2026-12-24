from __future__ import annotations

from typing import Protocol, runtime_checkable

from agent_fabric.core.security.value_objects.resolved_credential import (
    ResolvedCredential,
)
from agent_fabric.core.security.value_objects.credential_reference import (
    CredentialReference,
)
from agent_fabric.core.security.value_objects.credential_access_context import (
    CredentialAccessContext,
)


@runtime_checkable
class SecretProvider(Protocol):
    """Protocol for secret providers that can resolve credential references.

    SecretProviders translate credential references into usable credentials.
    Only one SecretProvider is active per provider at any time, and the
    same provider must use the same SecretProvider throughout an execution.

    The CredentialResolver is the only application component authorized
    to call a SecretProvider. Provider adapters must NOT call SecretProviders
    directly.
    """

    async def read_credential(
        self,
        *,
        reference: CredentialReference,
        context: CredentialAccessContext,
    ) -> ResolvedCredential:
        """Read and resolve a credential reference.

        Args:
            reference: The credential reference to resolve.
            context: The trusted execution context establishing who
                is requesting access and under what conditions.

        Returns:
            ResolvedCredential containing the credential value and metadata.

        Raises:
            CredentialNotFoundError: If the secret cannot be found or
                accessed.
            CredentialAccessDeniedError: If the caller is not authorized
                to access this credential.
            CredentialProviderError: If the secret provider adapter
                fails.
        """
        ...
