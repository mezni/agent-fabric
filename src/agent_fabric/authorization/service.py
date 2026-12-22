from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.authorization.context import AuthorizationContext, ResourceContext
from agent_fabric.authorization.decision import AuthorizationDecision, DecisionEffect
from agent_fabric.domain.models.authorization import Permission, Role, RoleAssignment, RolePermission
from agent_fabric.domain.models.identity import TeamMembership


class AuthorizationService:
    """RBAC evaluator with explicit tenant/team scope and deny-by-default ABAC guards.

    Resource attributes must be loaded by trusted server code. Never construct
    ResourceContext directly from untrusted request fields.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def authorize(
        self,
        *,
        membership_id,
        permission_key: str,
        context: AuthorizationContext,
        resource: ResourceContext,
    ) -> AuthorizationDecision:
        if resource.client_id is not None and resource.client_id != context.client_id:
            return AuthorizationDecision.deny(permission_key, "Resource belongs to another client.")
        if resource.team_id is not None and context.team_id != resource.team_id:
            return AuthorizationDecision.deny(permission_key, "Team context does not match resource.")

        stmt = (
            select(Permission.key, Role.scope, Role.client_id, Role.team_id)
            .select_from(RoleAssignment)
            .join(Role, Role.id == RoleAssignment.role_id)
            .join(RolePermission, RolePermission.role_id == Role.id)
            .join(Permission, Permission.id == RolePermission.permission_id)
            .where(
                RoleAssignment.membership_id == membership_id,
                Permission.key == permission_key,
                Role.scope.in_(("client", "team")),
                Role.client_id == context.client_id,
            )
        )
        rows = (await self.session.execute(stmt)).all()
        for _, scope, client_id, team_id in rows:
            if scope == "client" and client_id == context.client_id:
                return AuthorizationDecision(
                    DecisionEffect.PERMIT, "Matching client-scoped role grants permission.",
                    permission_key, __import__("datetime").datetime.now(__import__("datetime").timezone.utc),
                    policy_id="rbac.client-role",
                )
            if scope == "team" and context.team_id is not None and team_id == context.team_id:
                # Membership in the target team is independently required.
                team_stmt = select(TeamMembership.id).where(
                    TeamMembership.membership_id == membership_id,
                    TeamMembership.team_id == context.team_id,
                )
                if (await self.session.execute(team_stmt)).scalar_one_or_none() is not None:
                    return AuthorizationDecision(
                        DecisionEffect.PERMIT, "Matching team-scoped role grants permission.",
                        permission_key, __import__("datetime").datetime.now(__import__("datetime").timezone.utc),
                        policy_id="rbac.team-role",
                    )
        return AuthorizationDecision.deny(permission_key, "No applicable role grants this permission.")

    async def require(self, **kwargs) -> AuthorizationDecision:
        decision = await self.authorize(**kwargs)
        if not decision.allowed:
            return decision
        return decision
