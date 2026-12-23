from uuid import uuid4

import pytest

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authorization.entities.authorization_decision import (
    AuthorizationDecision,
)
from agent_fabric.core.authorization.enums.authorization_reason import (
    AuthorizationReason,
)
from agent_fabric.core.authorization.enums.role_scope_type import RoleScopeType
from agent_fabric.core.authorization.value_objects.permission_code import (
    PermissionCode,
)


def test_allowed_decision_requires_granted_reason() -> None:
    principal = AuthenticatedPrincipal.user(uuid4())

    with pytest.raises(ValueError):
        AuthorizationDecision(
            allowed=True,
            reason=AuthorizationReason.PERMISSION_NOT_GRANTED,
            principal=principal,
            permission=PermissionCode("agent.create"),
            scope_type=RoleScopeType.PLATFORM,
        )


def test_denied_decision_cannot_have_granted_reason() -> None:
    principal = AuthenticatedPrincipal.user(uuid4())

    with pytest.raises(ValueError):
        AuthorizationDecision(
            allowed=False,
            reason=AuthorizationReason.PERMISSION_GRANTED,
            principal=principal,
            permission=PermissionCode("agent.create"),
            scope_type=RoleScopeType.PLATFORM,
        )
