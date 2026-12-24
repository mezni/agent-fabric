from __future__ import annotations

from enum import StrEnum
from uuid import UUID

from agent_fabric.core.llm.value_objects.provider_type import ProviderType


class ProviderStatus(StrEnum):
    ACTIVE = "active"
    DISABLED = "disabled"
    DEPRECATED = "deprecated"


class ProviderDefinition:
    """Represents a configured LLM provider integration.

    Holds configuration metadata. Secret values are referenced through
    the SecretProvider architecture and never stored inline.
    """

    def __init__(
        self,
        *,
        id: UUID,
        provider_key: str,
        display_name: str,
        provider_type: ProviderType,
        status: ProviderStatus = ProviderStatus.ACTIVE,
        endpoint_reference: str | None = None,
        credential_reference: str | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> None:
        self.id = id
        self.provider_key = provider_key
        self.display_name = display_name
        self.provider_type = provider_type
        self.status = status
        self.endpoint_reference = endpoint_reference
        self.credential_reference = credential_reference
        self.created_at = created_at or datetime.now(datetime.UTC)
        self.updated_at = updated_at or datetime.now(datetime.UTC)
