from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


TENANT_SETTING = "app.current_client_id"


async def set_tenant_context(session: AsyncSession, client_id: UUID) -> None:
    """Set the tenant for the current PostgreSQL transaction.

    PostgreSQL's transaction-local setting is cleared automatically when the
    transaction ends. Call this before accessing tenant-protected tables.
    The empty/missing setting is intentionally treated as no tenant by RLS.
    """
    await session.execute(
        text("SELECT set_config(:setting_name, :setting_value, true)"),
        {
            "setting_name": TENANT_SETTING,
            "setting_value": str(client_id),
        },
    )


async def clear_tenant_context(session: AsyncSession) -> None:
    """Clear the tenant setting in the current transaction."""
    await session.execute(
        text("SELECT set_config(:setting_name, :setting_value, true)"),
        {
            "setting_name": TENANT_SETTING,
            "setting_value": "",
        },
    )
