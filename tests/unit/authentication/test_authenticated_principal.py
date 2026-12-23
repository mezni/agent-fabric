from uuid import uuid4

import pytest

from agent_fabric.core.authentication import (
    AuthenticatedPrincipal,
    PrincipalType,
)


def test_create_user_principal() -> None:
    user_id = uuid4()

    principal = AuthenticatedPrincipal.user(user_id)

    assert principal.principal_id == user_id
    assert principal.principal_type == PrincipalType.USER


def test_create_service_identity_principal() -> None:
    identity_id = uuid4()

    principal = AuthenticatedPrincipal.service_identity(identity_id)

    assert principal.principal_id == identity_id
    assert principal.principal_type == PrincipalType.SERVICE_IDENTITY


def test_principal_is_immutable() -> None:
    principal = AuthenticatedPrincipal.user(uuid4())

    with pytest.raises(AttributeError):
        principal.principal_id = uuid4()  # type: ignore[misc]


def test_principal_rejects_invalid_type() -> None:
    with pytest.raises(TypeError):
        AuthenticatedPrincipal(
            principal_id=uuid4(),
            principal_type="user",  # type: ignore[arg-type]
        )
