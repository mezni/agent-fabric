"""Persistence repositories for the organizational domain."""

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from agent_fabric.modules.organization.models import (
    Client,
    Environment,
    User,
    Workspace,
    WorkspaceMembership,
)


class OrganizationRepository:
    """Data access layer for organizational entities.

    Transaction ownership remains with the application service.
    Repository methods may flush, but never commit or rollback.
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    # ------------------------------------------------------------------
    # Clients
    # ------------------------------------------------------------------

    def get_client(self, client_id: UUID) -> Client | None:
        return self.session.get(Client, client_id)

    def get_client_by_slug(self, slug: str) -> Client | None:
        statement = select(Client).where(Client.slug == slug)
        return self.session.scalar(statement)

    def list_clients(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Client]:
        statement = select(Client).order_by(Client.name).offset(offset).limit(limit)
        return list(self.session.scalars(statement).all())

    def add_client(self, client: Client) -> Client:
        self.session.add(client)
        self.session.flush()
        return client

    # ------------------------------------------------------------------
    # Environments
    # ------------------------------------------------------------------

    def get_environment(
        self,
        client_id: UUID,
        environment_id: UUID,
    ) -> Environment | None:
        statement = select(Environment).where(
            Environment.id == environment_id,
            Environment.client_id == client_id,
        )
        return self.session.scalar(statement)

    def get_environment_by_type(
        self,
        client_id: UUID,
        environment_type: str,
    ) -> Environment | None:
        statement = select(Environment).where(
            Environment.client_id == client_id,
            Environment.type == environment_type,
        )
        return self.session.scalar(statement)

    def list_environments(
        self,
        client_id: UUID,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Environment]:
        statement = (
            select(Environment)
            .where(Environment.client_id == client_id)
            .order_by(Environment.name)
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.scalars(statement).all())

    def add_environment(self, environment: Environment) -> Environment:
        self.session.add(environment)
        self.session.flush()
        return environment

    # ------------------------------------------------------------------
    # Workspaces
    # ------------------------------------------------------------------

    def get_workspace(
        self,
        client_id: UUID,
        workspace_id: UUID,
    ) -> Workspace | None:
        statement = select(Workspace).where(
            Workspace.id == workspace_id,
            Workspace.client_id == client_id,
        )
        return self.session.scalar(statement)

    def get_workspace_by_slug(
        self,
        client_id: UUID,
        environment_id: UUID,
        slug: str,
    ) -> Workspace | None:
        statement = select(Workspace).where(
            Workspace.client_id == client_id,
            Workspace.environment_id == environment_id,
            Workspace.slug == slug,
        )
        return self.session.scalar(statement)

    def list_workspaces(
        self,
        client_id: UUID,
        *,
        environment_id: UUID | None = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Workspace]:
        statement: Select = select(Workspace).where(Workspace.client_id == client_id)

        if environment_id is not None:
            statement = statement.where(Workspace.environment_id == environment_id)

        statement = statement.order_by(Workspace.name).offset(offset).limit(limit)
        return list(self.session.scalars(statement).all())

    def add_workspace(self, workspace: Workspace) -> Workspace:
        self.session.add(workspace)
        self.session.flush()
        return workspace

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------

    def get_user(self, user_id: UUID) -> User | None:
        return self.session.get(User, user_id)

    def get_user_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.session.scalar(statement)

    def list_users(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[User]:
        statement = select(User).order_by(User.display_name).offset(offset).limit(limit)
        return list(self.session.scalars(statement).all())

    def add_user(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        return user

    # ------------------------------------------------------------------
    # Workspace memberships
    # ------------------------------------------------------------------

    def get_membership(
        self,
        workspace_id: UUID,
        membership_id: UUID,
    ) -> WorkspaceMembership | None:
        statement = select(WorkspaceMembership).where(
            WorkspaceMembership.id == membership_id,
            WorkspaceMembership.workspace_id == workspace_id,
        )
        return self.session.scalar(statement)

    def get_membership_by_user(
        self,
        workspace_id: UUID,
        user_id: UUID,
    ) -> WorkspaceMembership | None:
        statement = select(WorkspaceMembership).where(
            WorkspaceMembership.workspace_id == workspace_id,
            WorkspaceMembership.user_id == user_id,
        )
        return self.session.scalar(statement)

    def list_memberships(
        self,
        workspace_id: UUID,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[WorkspaceMembership]:
        statement = (
            select(WorkspaceMembership)
            .where(WorkspaceMembership.workspace_id == workspace_id)
            .order_by(WorkspaceMembership.created_at)
            .offset(offset)
            .limit(limit)
        )
        return list(self.session.scalars(statement).all())

    def add_membership(
        self,
        membership: WorkspaceMembership,
    ) -> WorkspaceMembership:
        self.session.add(membership)
        self.session.flush()
        return membership

    def delete_membership(self, membership: WorkspaceMembership) -> None:
        self.session.delete(membership)
        self.session.flush()

    def list_owner_memberships_for_update(
        self,
        workspace_id: UUID,
    ) -> list[WorkspaceMembership]:
        """Lock workspace owner memberships until transaction completion."""
        statement = (
            select(WorkspaceMembership)
            .where(
                WorkspaceMembership.workspace_id == workspace_id,
                WorkspaceMembership.role == "OWNER",
            )
            .order_by(WorkspaceMembership.id)
            .with_for_update()
        )
        return list(self.session.scalars(statement).all())

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    def flush(self) -> None:
        """Flush pending changes without committing the transaction."""
        self.session.flush()
