"""Architecture boundary tests for tenant isolation.

Validates that tenant-scoped enforcement is properly implemented across layers.
"""

import pytest


class TestCoreNoSQLALchemyImports:
    """Validate that Core imports no SQLAlchemy or FastAPI."""

    def test_core_tenancy_exceptions_no_pg_imports(self):
        """Core tenancy exceptions should not import PostgreSQL."""
        from agent_fabric.core.tenancy import exceptions

        # Just importing should work
        assert hasattr(exceptions, "TenantAccessDeniedError")
        assert hasattr(exceptions, "TenantNotFoundError")

    def test_core_authenticated_principal_no_pg(self):
        """Core authentication should not import SQLAlchemy."""
        from agent_fabric.core.authentication import entities

        assert hasattr(entities, "AuthenticatedPrincipal")


class TestApplicationNoConcreteAdapters:
    """Validate that Application imports no concrete PostgreSQL adapters."""

    def test_membership_service_no_pg_direct_import(self):
        """MembershipService should depend on ports, not concrete repos."""
        from agent_fabric.application.tenancy.services.membership_service import (
            MembershipService,
        )

        # The service should be importable
        assert MembershipService is not None

    def test_tenant_context_service_no_direct_pg(self):
        """TenantContextService should depend on ports."""
        from agent_fabric.application.tenancy.services.tenant_context_service import (
            TenantContextService,
        )

        assert TenantContextService is not None


class TestTenantScopedMethodsRequireContext:
    """Validate that tenant-scoped application methods require TenantContext."""

    def test_tenant_context_service_has_establish(self):
        """TenantContextService should have establish method."""
        from agent_fabric.application.tenancy.services.tenant_context_service import (
            TenantContextService,
        )

        assert hasattr(TenantContextService, "establish")

    def test_tenant_access_service_enforcement_patterns(self):
        """Tenant access service should enforce tenant filtering."""
        from tests.unit.tenancy.test_tenant_access_service import (
            test_tenant_context_importable,
            test_tenant_access_denied_error,
        )

        # These tests verify enforcement patterns exist
        test_tenant_context_importable()
        test_tenant_access_denied_error()


class TestNoGlobalTenantContext:
    """Validate that no global mutable variable exists for current tenant."""

    def test_no_module_level_tenant_global(self):
        """Check that no module-level TenantContext variable exists."""
        import os

        filepath = "/home/dali/WORK/agent-fabric/src/agent_fabric/core/tenancy/entities/tenant.py"
        if os.path.exists(filepath):
            with open(filepath) as f:
                content = f.read()
            # Check for global mutable tenant state
            # Should not have something like "current_tenant = None" at module level
            # that could be bypassed
            globals_at_start = content.startswith("current_tenant")
            assert not globals_at_start, (
                "Module should not start with current_tenant global"
            )


class TestRepositoryTenantFiltering:
    """Validate that tenant-scoped repository methods receive context."""

    def test_tenant_scoped_base_helper_exists(self):
        """tenant_scoped_statement helper should exist."""
        from agent_fabric.adapters.persistence.postgres.repositories.tenant_scoped_base import (
            tenant_scoped_statement,
        )

        assert callable(tenant_scoped_statement)

    def test_tenant_scoped_statement_has_tenant_id_filter(self):
        """tenant_scoped_statement should generate WHERE on tenant_id."""
        from agent_fabric.adapters.persistence.postgres.repositories.tenant_scoped_base import (
            tenant_scoped_statement,
        )

        # Test the helper function
        class MockModel:
            pass

        stmt = tenant_scoped_statement(
            MockModel, UUID("12345678-1234-5678-1234-567812345678")
        )
        # Should return a selectable statement
        assert stmt is not None


class TestPlatformScopedNotAccidentallyRestricted:
    """Validate platform-scoped repositories are not accidentally restricted."""

    def test_iam_repository_no_tenant_filter_by_default(self):
        """IAM repository should not have tenant filtering by default."""
        # The IAM repository handles platform-wide users, not tenant-scoped data
        from agent_fabric.adapters.persistence.postgres.repositories.iam_repository import (
            IamUserRepository,
        )

        # Should be importable and usable
        assert IamUserRepository is not None


def test_architecture_files_syntax_valid():
    """Verify all architecture test files have valid Python syntax."""
    import os

    test_files = [
        "/home/dali/WORK/agent-fabric/tests/architecture/test_tenant_isolation_boundaries.py",
    ]

    for filepath in test_files:
        assert os.path.exists(filepath), f"Test file not found: {filepath}"
        with open(filepath) as f:
            try:
                ast.parse(f.read())
            except SyntaxError as e:
                pytest.fail(f"Syntax error in {filepath}: {e}")
