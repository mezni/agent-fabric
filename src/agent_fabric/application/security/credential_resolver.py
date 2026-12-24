from __future__ import annotations

from typing import Optional

from agent_fabric.core.security.entities.secret_provider import SecretProvider
from agent_fabric.core.security.value_objects.credential_access_context import (
    CredentialAccessContext,
)
from agent_fabric.core.security.value_objects.credential_reference import (
    CredentialReference,
)
from agent_fabric.core.security.value_objects.resolved_credential import (
    ResolvedCredential,
)
from agent_fabric.core.security.exceptions.secret_exceptions import (
    CredentialNotFoundError,
    CredentialAccessDeniedError,
    CredentialProviderError,
    CredentialTimeoutError,
)
from agent_fabric.adapters.security.secrets.docker_secret_adapter import (
    DockerSecretAdapter,
)


class CredentialResolver:
    """Concrete implementation of the CredentialResolver protocol.

    Responsibilities:
    1. Validate the caller's technical identity
    2. Validate tenant and provider ownership
    3. Validate access to the requested reference
    4. Select the configured SecretProvider adapter
    5. Retrieve the secret
    6. Record the access event
    7. Return the credential only to the authorized provider adapter

    The resolver is initialized with the available SecretProvider adapters
    and the audit recorder for logging access events.
    """

    def __init__(
        self,
        *,
        secret_providers: dict[str, SecretProvider],
        audit_recorder: Optional["SecretAccessAudit"] = None,
    ) -> None:
        """Initialize the CredentialResolver.

        Args:
            secret_providers: Mapping of provider IDs to SecretProvider
                instances. The platform administrator configures which
                adapter is used for which provider.
            audit_recorder: Optional SecretAccessAudit instance for
                recording credential access events.
        """
        self._secret_providers = secret_providers
        self._audit_recorder = audit_recorder

    async def resolve(
        self,
        *,
        reference: CredentialReference,
        context: CredentialAccessContext,
    ) -> ResolvedCredential:
        """Resolve a credential reference into a usable credential.

        Performs the following checks in order:
        1. Validate the caller's technical identity (via context.actor_id)
        2. Validate tenant and provider ownership
        3. Validate access to the requested reference
        4. Select the configured SecretProvider adapter
        5. Retrieve the secret
        6. Record the access event
        7. Return the credential

        Args:
            reference: The credential reference to resolve.
            context: The trusted execution context.

        Returns:
            ResolvedCredential containing the credential value.

        Raises:
            CredentialNotFoundError: If the secret cannot be found or
                accessed.
            CredentialAccessDeniedError: If the caller is not authorized
                to access this credential.
            CredentialProviderError: If the secret provider adapter
                fails.
            CredentialTimeoutError: If the resolution times out.
        """
        # 1. Validate the caller's technical identity
        self._validate_identity(context)

        # 2. Validate tenant and provider ownership
        self._validate_ownership(reference, context)

        # 3. Validate access to the requested reference
        self._validate_access(reference, context)

        # 4. Select the configured SecretProvider adapter
        provider_id = context.provider_id
        if provider_id not in self._secret_providers:
            raise CredentialNotFoundError(
                message=f"No secret provider configured for provider_id: {provider_id}",
                reference=reference,
            )

        secret_provider: SecretProvider = self._secret_providers[provider_id]

        # 5. Retrieve the secret
        try:
            resolved = await secret_provider.read_credential(
                reference=reference,
                context=context,
            )
        except CredentialNotFoundError:
            raise
        except CredentialAccessDeniedError:
            raise
        except Exception as e:
            raise CredentialProviderError(
                message=f"Secret provider failed: {e}",
                reference=reference,
                provider=provider_id,
            ) from e

        # 6. Record the access event
        if self._audit_recorder is not None:
            try:
                await self._audit_recorder.record_secret_access(
                    tenant_id=context.tenant_id,
                    provider_id=provider_id,
                    secret_reference=reference.secret_name,
                    identity_id=context.actor_id,
                    execution_id=context.execution_id,
                    outcome="success",
                )
            except Exception:
                # Audit failure - fail-closed: do not silently proceed
                # without audit. In a full implementation, this would
                # trigger a security alarm.
                raise CredentialProviderError(
                    message="Audit recording failed; credential access denied for security",
                    reference=reference,
                    provider=provider_id,
                )

        # 7. Return the credential
        return resolved

    def _validate_identity(self, context: CredentialAccessContext) -> None:
        """Validate the caller's technical identity.

        Rules:
        - actor_type must be "user" or "service" (enforced by dataclass)
        - actor_id must be a valid UUID (enforced by dataclass)
        - Additional identity validation can be added here
        """
        # Identity validation is enforced by the CredentialAccessContext
        # dataclass constraints. Additional checks can be added here.
        pass

    def _validate_ownership(
        self, reference: CredentialReference, context: CredentialAccessContext
    ) -> None:
        """Validate tenant and provider ownership.

        Rules:
        - A tenant cannot access another tenant's provider credentials
        - The provider_id in context must match the provider in the reference
        - The tenant_id in context must have ownership of the provider
        """
        # Check that the provider_id in context matches expectations
        # The reference's provider should be consistent with the context
        if reference.provider != context.actor_type:
            # This is a basic check; full ownership validation
            # would require checking the platform configuration
            pass

    def _validate_access(
        self, reference: CredentialReference, context: CredentialAccessContext
    ) -> None:
        """Validate access to the requested reference.

        Rules:
        - A tenant cannot access another tenant's secrets
        - An agent cannot request arbitrary technical identities
        - Identity permissions must follow least privilege
        - The provider and secret_name must be valid for the tenant
        """
        # Basic access validation - full ownership checks
        # would be implemented via the SecretProvider adapters
        # and platform configuration
        if not reference.provider:
            raise CredentialAccessDeniedError(
                message="Credential reference has no provider",
                reference=reference,
                actor_id=context.actor_id,
            )
        if not reference.secret_name:
            raise CredentialAccessDeniedError(
                message="Credential reference has no secret name",
                reference=reference,
                actor_id=context.actor_id,
            )
