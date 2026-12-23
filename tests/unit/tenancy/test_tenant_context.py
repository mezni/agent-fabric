from uuid import uuid4

import pytest

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.tenancy import TenantContext


def test_create_tenant_context():
    principal = AuthenticatedPrincipal.user(uuid4())

    context = TenantContext.create(
        tenant_id=uuid4(),
        principal=principal,
    )

    assert context.tenant_id
    assert context.principal == principal
    assert context.established_at.tzinfo is not None


def test_tenant_context_is_immutable():
    context = TenantContext.create(
        tenant_id=uuid4(),
        principal=AuthenticatedPrincipal.user(uuid4()),
    )

    with pytest.raises(AttributeError):
        context.tenant_id = uuid4()
