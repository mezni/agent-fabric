from uuid import uuid4

import pytest

from agent_fabric.core.authorization.enums.role_scope_type import RoleScopeType
from agent_fabric.core.authorization.value_objects.authorization_scope import (
    AuthorizationScope,
)


def test_platform_scope_does_not_require_id() -> None:
    scope = AuthorizationScope(scope_type=RoleScopeType.PLATFORM)

    assert scope.scope_id is None


def test_tenant_scope_requires_id() -> None:
    with pytest.raises(ValueError):
        AuthorizationScope(scope_type=RoleScopeType.TENANT)


def test_platform_scope_rejects_id() -> None:
    with pytest.raises(ValueError):
        AuthorizationScope(
            scope_type=RoleScopeType.PLATFORM,
            scope_id=uuid4(),
        )


def test_tenant_scope_accepts_id() -> None:
    tenant_id = uuid4()

    scope = AuthorizationScope(
        scope_type=RoleScopeType.TENANT,
        scope_id=tenant_id,
    )

    assert scope.scope_id == tenant_id
