"""Tests for AgentDefinition entity."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from agent_fabric.core.agents.entities.agent_definition import AgentDefinition
from agent_fabric.core.agents.enums.agent_status import AgentStatus
from agent_fabric.core.agents.value_objects.agent_name import AgentName
from agent_fabric.core.agents.value_objects.agent_slug import AgentSlug
from agent_fabric.core.agents.value_objects.agent_description import AgentDescription


class TestAgentDefinition:
    """Test suite for AgentDefinition entity."""

    def test_generates_uuid(self):
        """AgentDefinition generates a UUID id."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
        )
        assert isinstance(definition.id, UUID)
        assert definition.id is not None

    def test_defaults_to_draft(self):
        """AgentDefinition defaults to DRAFT status."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
        )
        assert definition.status == AgentStatus.DRAFT

    def test_validates_tenant_id_and_timestamps(self):
        """AgentDefinition validates tenant ID and timestamps."""
        tenant_id = uuid4()
        definition = AgentDefinition(
            tenant_id=tenant_id,
            name="test-agent",
            slug="test-agent",
            description="A test agent",
        )
        assert definition.tenant_id == tenant_id
        # Timestamps should be set (naive comparison - just check they're not None)
        assert definition.created_at is not None
        assert definition.updated_at is not None
        # created_at should be <= updated_at
        assert definition.created_at <= definition.updated_at

    def test_allows_draft_edits(self):
        """AgentDefinition allows edits when in DRAFT status."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="original",
            slug="original",
            description="Original description",
            status=AgentStatus.DRAFT,
        )

        # Update name
        updated = definition.update_name("modified")
        assert updated.name.value == "modified"
        assert updated.status == AgentStatus.DRAFT
        assert updated.updated_at > definition.updated_at

        # Update slug
        updated = definition.update_slug("modified-slug")
        assert updated.slug.value == "modified-slug"
        assert updated.status == AgentStatus.DRAFT

        # Update description
        updated = definition.update_description("Modified description")
        assert updated.description.value == "Modified description"
        assert updated.status == AgentStatus.DRAFT

    def test_rejects_edits_after_activation(self):
        """AgentDefinition rejects edits after activation."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
            status=AgentStatus.ACTIVE,
        )

        try:
            definition.update_name("modified")
            assert False, "Should have raised ValueError when editing ACTIVE agent"
        except ValueError as e:
            assert "DRAFT" in str(e)

        try:
            definition.update_slug("modified-slug")
            assert False, "Should have raised ValueError when editing ACTIVE agent"
        except ValueError as e:
            assert "DRAFT" in str(e)

        try:
            definition.update_description("Modified")
            assert False, "Should have raised ValueError when editing ACTIVE agent"
        except ValueError as e:
            assert "DRAFT" in str(e)

    def test_rejects_edits_after_archival(self):
        """AgentDefinition rejects edits after archival."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
            status=AgentStatus.ARCHIVED,
        )

        try:
            definition.update_name("modified")
            assert False, "Should have raised ValueError when editing ARCHIVED agent"
        except ValueError as e:
            assert "DRAFT" in str(e) or "archived" in str(e).lower()

    def test_allows_activation_from_draft(self):
        """AgentDefinition allows activation from DRAFT."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
            status=AgentStatus.DRAFT,
        )

        # Publishing transitions from DRAFT to ACTIVE
        published = definition.publish()
        assert published.status == AgentStatus.ACTIVE
        assert published.is_active()
        # Timestamp should be updated
        assert published.updated_at >= definition.updated_at

    def test_rejects_activation_from_archived(self):
        """AgentDefinition rejects activation from ARCHIVED."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
            status=AgentStatus.ARCHIVED,
        )

        try:
            definition.publish()
            assert False, "Should have raised ValueError when publishing ARCHIVED agent"
        except ValueError as e:
            assert "DRAFT" in str(e) or "archived" in str(e).lower()

    def test_archives_successfully(self):
        """AgentDefinition archives successfully."""
        # From DRAFT
        definition_draft = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
            status=AgentStatus.DRAFT,
        )
        archived = definition_draft.archive()
        assert archived.status == AgentStatus.ARCHIVED
        assert archived.is_archived()

        # From ACTIVE
        definition_active = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
            status=AgentStatus.ACTIVE,
        )
        archived = definition_active.archive()
        assert archived.status == AgentStatus.ARCHIVED
        assert archived.is_archived()

    def test_updates_timestamps_on_successful_changes(self):
        """AgentDefinition updates timestamps on successful changes."""
        tenant_id = uuid4()
        definition = AgentDefinition(
            tenant_id=tenant_id,
            name="original",
            slug="original",
            description="Original",
            status=AgentStatus.DRAFT,
        )

        # Update name should update timestamp
        updated = definition.update_name("modified")
        assert updated.updated_at > definition.updated_at

        # Archive should update timestamp
        archived = definition.archive()
        assert archived.updated_at > definition.updated_at

        # Publish should update timestamp
        published = definition.publish()
        assert published.updated_at > definition.updated_at

    def test_equality(self):
        """AgentDefinition equality comparison."""
        tid = uuid4()
        def1 = AgentDefinition(
            tenant_id=tid,
            name="test-agent",
            slug="test-agent",
            description="A test agent",
        )
        def2 = AgentDefinition(
            tenant_id=tid,
            name="test-agent",
            slug="test-agent",
            description="A test agent",
        )
        def3 = AgentDefinition(
            tenant_id=uuid4(),  # different tenant
            name="test-agent",
            slug="test-agent",
            description="A test agent",
        )

        assert def1 == def2  # Same values = equal
        assert def1 != def3  # Different tenant = not equal
        assert hash(def1) == hash(def2)  # Hash consistency

    def test_immutability_of_value_objects(self):
        """AgentDefinition uses immutable value objects."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="test-agent",
            slug="test-agent",
            description="A test agent",
        )

        # The name, slug, and description are AgentName/AgentSlug/AgentDescription
        # which are frozen dataclasses - should not be modifiable
        try:
            definition.name.value = "modified"
            assert False, "Should not be able to modify embedded value object"
        except (AttributeError, TypeError):
            pass  # Expected

    def test_repr(self):
        """AgentDefinition has useful repr."""
        definition = AgentDefinition(
            tenant_id=uuid4(),
            name="code-reviewer",
            slug="code-reviewer",
            description="Reviews code",
        )
        repr_str = repr(definition)
        assert "code-reviewer" in repr_str
