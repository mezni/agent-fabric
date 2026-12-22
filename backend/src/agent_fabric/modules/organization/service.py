"""Application service for the organizational domain."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from agent_fabric.modules.organization.exceptions import (
    DuplicateResourceError,
    InactiveUserError,
    InvalidOrganizationOperationError,
    LastWorkspaceOwnerError,
    OrganizationIntegrityError,
    PrivilegedRoleAssignmentError,
    ResourceNotFoundError,
)
from agent_fabric.modules.organization.models import (
    Client,
    ClientStatus,
    Environment,
    EnvironmentStatus,
    User,
    UserStatus,
    Workspace,
    WorkspaceMembership,
    WorkspaceRole,
    WorkspaceStatus,
)
from agent_fabric.modules.organization.repository import OrganizationRepository
from agent_fabric.modules.organization.schemas import (
    ClientCreate,
    ClientUpdate,
    EnvironmentCreate,
    EnvironmentUpdate,
    UserCreate,
    UserUpdate,
    WorkspaceCreate,
    WorkspaceUpdate,
)


@dataclass(frozen=True, slots=True)
class ActorContext:
    """Authenticated actor context supplied by the API layer."""

    user_id: UUID


class OrganizationService:
    """Application use cases and business rules for organization data."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = OrganizationRepository(session)

    def _rollback_integrity_error(self, error: IntegrityError) -> None:
        self.session.rollback()
        raise OrganizationIntegrityError(
            "The operation violates an organizational database constraint."
        ) from error

    # ------------------------------------------------------------------
    # Clients
    # ------------------------------------------------------------------

    def create_client(self, data: ClientCreate) -> Client:
        client = Client(name=data.name, slug=data.slug)
        try:
            result = self.repository.add_client(client)
            self.session.commit()
            return result
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    def update_client(
        self,
        client_id: UUID,
        data: ClientUpdate,
    ) -> Client:
        client = self.repository.get_client(client_id)
        if client is None:
            raise ResourceNotFoundError("Client not found.")

        changes = data.model_dump(exclude_unset=True)
        if not changes:
            return client

        for field, value in changes.items():
            setattr(client, field, value.value if hasattr(value, "value") else value)

        try:
            self.session.flush()
            self.session.commit()
            return client
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    # ------------------------------------------------------------------
    # Environments
    # ------------------------------------------------------------------

    def create_environment(
        self,
        client_id: UUID,
        data: EnvironmentCreate,
    ) -> Environment:
        client = self.repository.get_client(client_id)
        if client is None:
            raise ResourceNotFoundError("Client not found.")

        if client.status != ClientStatus.ACTIVE.value:
            raise InvalidOrganizationOperationError(
                "Cannot create an environment for an inactive client."
            )

        environment = Environment(
            client_id=client_id,
            name=data.name,
            type=data.type.value,
        )

        try:
            result = self.repository.add_environment(environment)
            self.session.commit()
            return result
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    def update_environment(
        self,
        client_id: UUID,
        environment_id: UUID,
        data: EnvironmentUpdate,
    ) -> Environment:
        environment = self.repository.get_environment(client_id, environment_id)
        if environment is None:
            raise ResourceNotFoundError("Environment not found.")

        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(environment, field, value.value if hasattr(value, "value") else value)

        try:
            self.session.flush()
            self.session.commit()
            return environment
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    # ------------------------------------------------------------------
    # Workspaces
    # ------------------------------------------------------------------

    def create_workspace(
        self,
        client_id: UUID,
        environment_id: UUID,
        data: WorkspaceCreate,
        *,
        initial_owner_id: UUID,
    ) -> Workspace:
        """Create a workspace and its initial owner atomically."""
        environment = self.repository.get_environment(client_id, environment_id)
        if environment is None:
            raise ResourceNotFoundError("Environment not found.")

        if environment.status != EnvironmentStatus.ACTIVE.value:
            raise InvalidOrganizationOperationError(
                "Cannot create a workspace in an inactive environment."
            )

        owner = self.repository.get_user(initial_owner_id)
        if owner is None:
            raise ResourceNotFoundError("Initial owner not found.")
        if owner.status != UserStatus.ACTIVE.value:
            raise InactiveUserError("An inactive user cannot own a workspace.")

        workspace = Workspace(
            client_id=client_id,
            environment_id=environment_id,
            name=data.name,
            slug=data.slug,
        )

        try:
            self.session.add(workspace)
            self.session.flush()

            membership = WorkspaceMembership(
                workspace_id=workspace.id,
                user_id=owner.id,
                role=WorkspaceRole.OWNER.value,
            )
            self.repository.add_membership(membership)

            self.session.commit()
            return workspace
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    def update_workspace(
        self,
        client_id: UUID,
        workspace_id: UUID,
        data: WorkspaceUpdate,
    ) -> Workspace:
        workspace = self.repository.get_workspace(client_id, workspace_id)
        if workspace is None:
            raise ResourceNotFoundError("Workspace not found.")

        changes = data.model_dump(exclude_unset=True)
        if (
            changes.get("status") == WorkspaceStatus.ARCHIVED
            or changes.get("status") == WorkspaceStatus.ARCHIVED.value
        ):
            changes["status"] = WorkspaceStatus.ARCHIVED.value

        for field, value in changes.items():
            setattr(workspace, field, value.value if hasattr(value, "value") else value)

        try:
            self.session.flush()
            self.session.commit()
            return workspace
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------

    def create_user(self, data: UserCreate) -> User:
        normalized_email = str(data.email).strip().lower()
        user = User(
            email=normalized_email,
            display_name=data.display_name,
        )

        try:
            result = self.repository.add_user(user)
            self.session.commit()
            return result
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    def update_user(self, user_id: UUID, data: UserUpdate) -> User:
        user = self.repository.get_user(user_id)
        if user is None:
            raise ResourceNotFoundError("User not found.")

        changes = data.model_dump(exclude_unset=True)
        if "email" in changes and changes["email"] is not None:
            changes["email"] = str(changes["email"]).strip().lower()

        for field, value in changes.items():
            setattr(user, field, value.value if hasattr(value, "value") else value)

        try:
            self.session.flush()
            self.session.commit()
            return user
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    # ------------------------------------------------------------------
    # Memberships
    # ------------------------------------------------------------------

    def add_membership(
        self,
        client_id: UUID,
        workspace_id: UUID,
        user_id: UUID,
        role: WorkspaceRole,
        *,
        actor: ActorContext,
    ) -> WorkspaceMembership:
        workspace = self.repository.get_workspace(client_id, workspace_id)
        if workspace is None:
            raise ResourceNotFoundError("Workspace not found.")

        if workspace.status != WorkspaceStatus.ACTIVE.value:
            raise InvalidOrganizationOperationError("Cannot add members to an archived workspace.")

        actor_membership = self.repository.get_membership_by_user(
            workspace_id,
            actor.user_id,
        )
        if actor_membership is None:
            raise PrivilegedRoleAssignmentError("The actor is not a member of this workspace.")

        if actor_membership.role not in {
            WorkspaceRole.OWNER.value,
            WorkspaceRole.ADMIN.value,
        }:
            raise PrivilegedRoleAssignmentError(
                "Only workspace owners and administrators can manage memberships."
            )

        if role == WorkspaceRole.OWNER and actor_membership.role != WorkspaceRole.OWNER.value:
            raise PrivilegedRoleAssignmentError("Only an owner can assign the OWNER role.")

        user = self.repository.get_user(user_id)
        if user is None:
            raise ResourceNotFoundError("User not found.")
        if user.status != UserStatus.ACTIVE.value:
            raise InactiveUserError("An inactive user cannot join a workspace.")

        if self.repository.get_membership_by_user(workspace_id, user_id):
            raise DuplicateResourceError("The user is already a member of this workspace.")

        membership = WorkspaceMembership(
            workspace_id=workspace_id,
            user_id=user_id,
            role=role.value,
        )

        try:
            result = self.repository.add_membership(membership)
            self.session.commit()
            return result
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    def update_membership_role(
        self,
        client_id: UUID,
        workspace_id: UUID,
        membership_id: UUID,
        role: WorkspaceRole,
        *,
        actor: ActorContext,
    ) -> WorkspaceMembership:
        workspace = self.repository.get_workspace(client_id, workspace_id)
        if workspace is None:
            raise ResourceNotFoundError("Workspace not found.")

        membership = self.repository.get_membership(workspace_id, membership_id)
        if membership is None:
            raise ResourceNotFoundError("Membership not found.")

        actor_membership = self.repository.get_membership_by_user(
            workspace_id,
            actor.user_id,
        )
        if actor_membership is None or actor_membership.role != WorkspaceRole.OWNER.value:
            raise PrivilegedRoleAssignmentError(
                "Only a workspace owner can change membership roles."
            )

        if membership.role == WorkspaceRole.OWNER.value:
            if role != WorkspaceRole.OWNER:
                self._ensure_another_active_owner(workspace_id, membership.user_id)

        membership.role = role.value

        try:
            self.session.flush()
            self.session.commit()
            return membership
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    def remove_membership(
        self,
        client_id: UUID,
        workspace_id: UUID,
        membership_id: UUID,
        *,
        actor: ActorContext,
    ) -> None:
        workspace = self.repository.get_workspace(client_id, workspace_id)
        if workspace is None:
            raise ResourceNotFoundError("Workspace not found.")

        membership = self.repository.get_membership(workspace_id, membership_id)
        if membership is None:
            raise ResourceNotFoundError("Membership not found.")

        actor_membership = self.repository.get_membership_by_user(
            workspace_id,
            actor.user_id,
        )
        if actor_membership is None or actor_membership.role not in {
            WorkspaceRole.OWNER.value,
            WorkspaceRole.ADMIN.value,
        }:
            raise PrivilegedRoleAssignmentError(
                "Only workspace owners and administrators can remove members."
            )

        if (
            membership.role == WorkspaceRole.OWNER.value
            and actor_membership.role != WorkspaceRole.OWNER.value
        ):
            raise PrivilegedRoleAssignmentError("Only a workspace owner can remove another owner.")

        if membership.role == WorkspaceRole.OWNER.value:
            self._ensure_another_active_owner(workspace_id, membership.user_id)

        try:
            self.repository.delete_membership(membership)
            self.session.commit()
        except IntegrityError as error:
            self._rollback_integrity_error(error)

    def _ensure_another_active_owner(
        self,
        workspace_id: UUID,
        excluded_user_id: UUID,
    ) -> None:
        # PostgreSQL locks the owner rows until the transaction commits
        # or rolls back. This serializes concurrent owner removals.
        owner_memberships = self.repository.list_owner_memberships_for_update(workspace_id)

        for membership in owner_memberships:
            if (
                membership.user_id != excluded_user_id
                and membership.user.status == UserStatus.ACTIVE.value
            ):
                return

        raise LastWorkspaceOwnerError(
            "The last active workspace owner cannot be removed or demoted."
        )
