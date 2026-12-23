from __future__ import annotations

from datetime import datetime, timezone
from dataclasses import dataclass, field
from uuid import UUID, uuid4

from agent_fabric.core.agents.enums.agent_status import AgentStatus
from agent_fabric.core.agents.exceptions import InvalidAgentTransitionError
from agent_fabric.core.agents.value_objects.agent_name import AgentName
from agent_fabric.core.agents.value_objects.agent_slug import AgentSlug
from agent_fabric.core.agents.value_objects.agent_description import AgentDescription
from agent_fabric.core.agents.value_objects.agent_capability import AgentCapability


@dataclass(slots=True)
class AgentDefinition:
    """Logical identity of an agent across its versions.

    Represents the agent concept independent of any specific version.
    Owned by a tenant. Status flows: DRAFT -> ACTIVE -> ARCHIVED.
    Published versions are immutable; changes require a new version.
    """

    id: UUID
    tenant_id: UUID
    name: AgentName
    slug: AgentSlug
    description: AgentDescription
    status: AgentStatus
    created_at: datetime
    updated_at: datetime
    _version_count: int = field(default=0, repr=False, compare=False)

    def __init__(
        self,
        id: UUID | None = None,
        tenant_id: UUID | None = None,
        name: str | None = None,
        slug: str | None = None,
        description: str | None = None,
        status: AgentStatus | None = None,
    ):
        # Generate UUID if not provided
        object.__setattr__(self, "id", id or uuid4())

        # Set tenant_id if provided
        object.__setattr__(self, "tenant_id", tenant_id or UUID(int=0))

        # Create value objects (validates and normalizes)
        if isinstance(name, AgentName):
            name_obj = name
        else:
            name_obj = (
                AgentName.create(name) if name else AgentName.create("unnamed-agent")
            )
        object.__setattr__(self, "name", name_obj)
        if isinstance(slug, AgentSlug):
            slug_obj = slug
        else:
            slug_obj = (
                AgentSlug.create(slug) if slug else AgentSlug.create("unnamed-agent")
            )
        object.__setattr__(self, "slug", slug_obj)
        if isinstance(description, AgentDescription):
            desc_obj = description
        else:
            desc_obj = (
                AgentDescription.create(description)
                if description
                else AgentDescription.create("")
            )
        object.__setattr__(self, "description", desc_obj)

        # Set status - default to DRAFT
        object.__setattr__(self, "status", status or AgentStatus.DRAFT)

        # Set timestamps
        now = datetime.now(timezone.utc)
        object.__setattr__(self, "created_at", now)
        object.__setattr__(self, "updated_at", now)

        # Increment version count
        object.__setattr__(self, "_version_count", 0)

    def next_version_number(self) -> int:
        """Get the next version number for a new AgentVersion."""
        return self._version_count + 1

    def increment_version(self) -> AgentDefinition:
        """Return a new AgentDefinition with incremented version count."""
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=self.name,
            slug=self.slug,
            description=self.description,
            status=self.status,
            # Note: This reconstruction uses the constructor which
            # will re-validate. For production, we'd use a different approach.
            _version_count=self._version_count + 1,
        )

    def is_editable(self) -> bool:
        """Check if the agent definition is in a modifiable state."""
        return self.status == AgentStatus.DRAFT

    def is_active(self) -> bool:
        """Check if the agent is available for workflow selection."""
        return self.status == AgentStatus.ACTIVE

    def is_archived(self) -> bool:
        """Check if the agent is archived."""
        return self.status == AgentStatus.ARCHIVED

    def can_publish(self) -> bool:
        """Check if the agent can be published (must be DRAFT)."""
        return self.status == AgentStatus.DRAFT

    def can_archive(self) -> bool:
        """Check if the agent can be archived (DRAFT or ACTIVE)."""
        return self.status in (AgentStatus.DRAFT, AgentStatus.ACTIVE)

    def transition_to(self, new_status: AgentStatus) -> AgentDefinition:
        """Transition to a new status, returning a new AgentDefinition."""
        if new_status == AgentStatus.ACTIVE and self.status == AgentStatus.DRAFT:
            # Moving from DRAFT to ACTIVE
            return AgentDefinition(
                id=self.id,
                tenant_id=self.tenant_id,
                name=self.name,
                slug=self.slug,
                description=self.description,
                status=new_status,
            )
        if new_status == AgentStatus.ARCHIVED:
            return AgentDefinition(
                id=self.id,
                tenant_id=self.tenant_id,
                name=self.name,
                slug=self.slug,
                description=self.description,
                status=new_status,
            )
        if new_status == AgentStatus.DRAFT:
            # Can always go back to DRAFT
            return AgentDefinition(
                id=self.id,
                tenant_id=self.tenant_id,
                name=self.name,
                slug=self.slug,
                description=self.description,
                status=new_status,
            )
        # Same status - return self-like object
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=self.name,
            slug=self.slug,
            description=self.description,
            status=new_status,
        )
        if new_status == AgentStatus.DRAFT:
            # Can always go back to DRAFT
            return AgentDefinition(
                id=self.id,
                tenant_id=self.tenant_id,
                name=self.name,
                slug=self.slug,
                description=self.description,
                status=new_status,
                created_at=self.created_at,
                updated_at=datetime.now(timezone.utc),
                _version_count=self._version_count,
            )
        # Same status - return self-like object
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=self.name,
            slug=self.slug,
            description=self.description,
            status=new_status,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
            _version_count=self._version_count,
        )

    def update_name(self, new_name: str) -> AgentDefinition:
        """Update the agent name (only allowed in DRAFT status)."""
        if self.status != AgentStatus.DRAFT:
            raise ValueError(
                f"Cannot update agent name: agent is {self.status.value}, "
                f"only DRAFT agents can be edited"
            )
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=new_name,
            slug=self.slug.value,
            description=self.description.value,
            status=self.status,
        )

    def update_slug(self, new_slug: str) -> AgentDefinition:
        """Update the agent slug (only allowed in DRAFT status)."""
        if self.status != AgentStatus.DRAFT:
            raise ValueError(
                f"Cannot update agent slug: agent is {self.status.value}, "
                f"only DRAFT agents can be edited"
            )
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=self.name.value,
            slug=new_slug,
            description=self.description.value,
            status=self.status,
        )

    def update_description(self, new_description: str) -> AgentDefinition:
        """Update the agent description (only allowed in DRAFT status)."""
        if self.status != AgentStatus.DRAFT:
            raise ValueError(
                f"Cannot update agent description: agent is {self.status.value}, "
                f"only DRAFT agents can be edited"
            )
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=self.name.value,
            slug=self.slug.value,
            description=new_description,
            status=self.status,
        )

    def publish(self) -> AgentDefinition:
        """Transition from DRAFT to ACTIVE (publish)."""
        if self.status != AgentStatus.DRAFT:
            raise ValueError(
                f"Cannot publish agent: agent is {self.status.value}, "
                f"only DRAFT agents can be published"
            )
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=self.name.value,
            slug=self.slug.value,
            description=self.description.value,
            status=AgentStatus.ACTIVE,
        )

    def archive(self) -> AgentDefinition:
        """Archive the agent (only allowed for DRAFT or ACTIVE).

        Returns a new AgentDefinition with ARCHIVED status.
        The existing agent instance is not mutated.
        """
        if self.status not in (AgentStatus.DRAFT, AgentStatus.ACTIVE):
            raise ValueError(
                f"Cannot archive agent: agent is {self.status.value}, "
                f"only DRAFT or ACTIVE agents can be archived"
            )
        return AgentDefinition(
            id=self.id,
            tenant_id=self.tenant_id,
            name=self.name.value,
            slug=self.slug.value,
            description=self.description.value,
            status=AgentStatus.ARCHIVED,
        )

    def assert_can_publish(self) -> None:
        """Validate that the agent can be published.

        Raises InvalidAgentTransitionError if the agent is archived.
        """
        if self.status == AgentStatus.ARCHIVED:
            raise InvalidAgentTransitionError("An archived agent cannot be published.")

    def activate(self) -> None:
        """Transition the agent from DRAFT to ACTIVE status.

        Updates the updated_at timestamp. Has no effect if the agent
        is already ACTIVE or ARCHIVED.
        """
        self.assert_can_publish()

        if self.status == AgentStatus.DRAFT:
            self.status = AgentStatus.ACTIVE
            self.updated_at = datetime.now(timezone.utc)

    def archive(self) -> None:
        """Transition the agent to ARCHIVED status.

        No-op if the agent is already ARCHIVED. Updates the
        updated_at timestamp.
        """
        if self.status == AgentStatus.ARCHIVED:
            return
        self.status = AgentStatus.ARCHIVED
        self.updated_at = datetime.now(timezone.utc)

    @property
    def can_execute(self) -> bool:
        """Check if the agent can be selected for new executions.

        Returns True only when the agent status is ACTIVE.
        """
        return self.status == AgentStatus.ACTIVE

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, AgentDefinition):
            return NotImplemented
        return (
            self.tenant_id == other.tenant_id
            and self.name == other.name
            and self.slug == other.slug
            and self.description == other.description
            and self.status == other.status
        )

    def __hash__(self) -> int:
        return hash(
            (
                self.tenant_id,
                self.name.value,
                self.slug.value,
                self.description.value,
                self.status.value,
            )
        )

    def __repr__(self) -> str:
        return (
            f"AgentDefinition(id={self.id}, tenant_id={self.tenant_id}, "
            f"name={self.name.value!r}, slug={self.slug.value!r}, "
            f"status={self.status.value})"
        )
