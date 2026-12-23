from sqlalchemy import select


def tenant_scoped_statement(model, tenant_id):
    """
    Build a SQL SELECT statement filtered by tenant_id.

    This helper ensures that tenant-scoped queries always include
    a tenant filter, preventing accidental cross-tenant data access.

    Args:
        model: The SQLAlchemy ORM model class.
        tenant_id: The tenant UUID to filter by.

    Returns:
        A SQLAlchemy select() statement with model.tenant_id == tenant_id.
    """
    return select(model).where(model.tenant_id == tenant_id)
