from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(slots=True)
class AgentDraft:
    agent_id: UUID
    tenant_id: UUID
    configuration_json: str
    based_on_version: int | None = None
    id: UUID = None  # type: ignore[assignment]
    revision: int = 1
    created_at: datetime = None  # type: ignore[assignment]
    updated_at: datetime = None  # type: ignore[assignment]
    updated_by: UUID | None = None

    def __post_init__(self) -> None:
        if self.id is None:
            self.id = uuid4()

        now = datetime.now(UTC)

        if self.created_at is None:
            self.created_at = now

        if self.updated_at is None:
            self.updated_at = now

        if self.revision < 1:
            raise ValueError("Draft revision must be positive.")

        if self.based_on_version is not None and self.based_on_version < 1:
            raise ValueError("Base version must be positive.")

        if not self.configuration_json.strip():
            raise ValueError("Draft configuration cannot be empty.")

        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("Draft timestamps must be timezone-aware.")

    def update_configuration(
        self,
        configuration_json: str,
        *,
        updated_by: UUID | None = None,
    ) -> None:
        if not configuration_json.strip():
            raise ValueError("Draft configuration cannot be empty.")

        self.configuration_json = configuration_json
        self.revision += 1
        self.updated_at = datetime.now(UTC)
        self.updated_by = updated_by
