import pytest

from agent_fabric.core.tenancy import Tenant, TenantStatus


def test_create_tenant():
    tenant = Tenant(name=" Acme Corporation ", slug="ACME")

    assert tenant.name == "Acme Corporation"
    assert tenant.slug == "acme"
    assert tenant.status == TenantStatus.ACTIVE
    assert tenant.is_active


@pytest.mark.parametrize(
    "slug",
    ["", "-acme", "acme-", "acme corp", "acme_", "a" * 64],
)
def test_invalid_slug(slug):
    with pytest.raises(ValueError):
        Tenant(name="Acme", slug=slug)


def test_rename_tenant():
    tenant = Tenant(name="Acme", slug="acme")
    tenant.rename("Acme Group")

    assert tenant.name == "Acme Group"


def test_suspend_tenant():
    tenant = Tenant(name="Acme", slug="acme")
    tenant.suspend()

    assert tenant.status == TenantStatus.SUSPENDED
    assert not tenant.is_active


def test_disable_tenant():
    tenant = Tenant(name="Acme", slug="acme")
    tenant.disable()

    assert tenant.status == TenantStatus.DISABLED
    assert not tenant.is_active


def test_invalid_name():
    with pytest.raises(ValueError):
        Tenant(name=" ", slug="acme")
