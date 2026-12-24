from __future__ import annotations

from typing import Protocol, runtime_checkable

from agent_fabric.core.security.value_objects.credential_reference import (
    CredentialReference,
)
from agent_fabric.core.security.value_objects.credential_access_context import (
    CredentialAccessContext,
)
from agent_fabric.core.llm.value_objects.model_reference import ModelReference


@runtime_checkable
class CredentialResolver(Protocol):
    """Protocol for resolving credential references into usable credentials.

    The CredentialResolver is the only application component responsible
    for translating a credential reference into a usable credential. It
    is NOT exposed as an agent-callable tool.

    All credential resolution goes through this central component to
    ensure consistent authorization, auditing, and access controls.
    """

    async def resolve(
        self,
        *,
        reference: CredentialReference,
        context: CredentialAccessContext,
    ) -> "ResolvedCredential":
        """Resolve a credential reference into a usable credential.

        Performs the following checks:
        1. Validate the caller's technical identity
        2. Validate tenant and provider ownership
        3. Validate access to the requested reference
        4. Select the configured SecretProvider adapter
        5. Retrieve the secret
        6. Record the access event
        7. Return the credential only to the authorized provider adapter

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
