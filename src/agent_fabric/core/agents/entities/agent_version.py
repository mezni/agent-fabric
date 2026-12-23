import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(frozen=True, slots=True)
class AgentVersion:
    agent_id: UUID
    tenant_id: UUID
    version: int
    configuration_json: str
    checksum: str
    published_by: UUID
    published_at: datetime
    id: UUID

    @classmethod
    def create(
        cls,
        *,
        agent_id: UUID,
        tenant_id: UUID,
        version: int,
        configuration_json: str,
        published_by: UUID,
    ) -> "AgentVersion":
        if version < 1:
            raise ValueError("Agent version must be positive.")

        try:
            configuration = json.loads(configuration_json)
        except json.JSONDecodeError as exc:
            raise ValueError("Version configuration must be valid JSON.") from exc

        if not isinstance(configuration, dict):
            raise ValueError("Version configuration must be a JSON object.")

        canonical_json = json.dumps(
            configuration,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )

        checksum = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

        return cls(
            id=uuid4(),
            agent_id=agent_id,
            tenant_id=tenant_id,
            version=version,
            configuration_json=canonical_json,
            checksum=checksum,
            published_by=published_by,
            published_at=datetime.now(UTC),
        )

    def verify_integrity(self) -> bool:
        calculated = hashlib.sha256(self.configuration_json.encode("utf-8")).hexdigest()

        return calculated == self.checksum
