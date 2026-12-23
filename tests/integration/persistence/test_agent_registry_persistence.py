from uuid import uuid4

import pytest
from sqlalchemy import insert, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.persistence.postgres.models.agent_model import (
    AgentModel,
)
from agent_fabric.adapters.persistence.postgres.models.agent_draft_model import (
    AgentDraftModel,
)
from agent_fabric.adapters.persistence.postgres.models.agent_version_model import (
    AgentVersionModel,
)


@pytest.mark.asyncio
async def test_create_agent(
    db_session: AsyncSession,
    tenant_id,
) -> None:
    agent = AgentModel(
        tenant_id=tenant_id,
        name="Code Reviewer",
        slug="code-reviewer",
        description="Reviews source code.",
        status="draft",
    )

    db_session.add(agent)
    await db_session.flush()

    result = await db_session.scalar(
        select(AgentModel).where(AgentModel.id == agent.id)
    )

    assert result is not None
    assert result.tenant_id == tenant_id
    assert result.slug == "code-reviewer"


@pytest.mark.asyncio
async def test_agent_slug_is_unique_per_tenant(
    db_session: AsyncSession,
    tenant_id,
) -> None:
    db_session.add_all(
        [
            AgentModel(
                tenant_id=tenant_id,
                name="First Agent",
                slug="same-slug",
                status="draft",
            ),
            AgentModel(
                tenant_id=tenant_id,
                name="Second Agent",
                slug="same-slug",
                status="draft",
            ),
        ]
    )

    with pytest.raises(IntegrityError):
        await db_session.flush()

    await db_session.rollback()


@pytest.mark.asyncio
async def test_one_draft_per_agent(
    db_session: AsyncSession,
    tenant_id,
) -> None:
    agent = AgentModel(
        tenant_id=tenant_id,
        name="Reviewer",
        slug=f"reviewer-{uuid4().hex[:8]}",
        status="draft",
    )
    db_session.add(agent)
    await db_session.flush()

    configuration = {
        "api_version": "agent-fabric/v1",
        "agent": {"name": "Reviewer"},
    }

    db_session.add_all(
        [
            AgentDraftModel(
                tenant_id=tenant_id,
                agent_id=agent.id,
                configuration=configuration,
                revision=1,
            ),
            AgentDraftModel(
                tenant_id=tenant_id,
                agent_id=agent.id,
                configuration=configuration,
                revision=1,
            ),
        ]
    )

    with pytest.raises(IntegrityError):
        await db_session.flush()

    await db_session.rollback()


@pytest.mark.asyncio
async def test_version_number_is_unique_per_agent(
    db_session: AsyncSession,
    tenant_id,
) -> None:
    agent = AgentModel(
        tenant_id=tenant_id,
        name="Reviewer",
        slug=f"reviewer-{uuid4().hex[:8]}",
        status="active",
    )
    db_session.add(agent)
    await db_session.flush()

    configuration = {
        "api_version": "agent-fabric/v1",
        "agent": {"name": "Reviewer"},
    }

    version_data = {
        "tenant_id": tenant_id,
        "agent_id": agent.id,
        "version": 1,
        "configuration": configuration,
        "checksum": "a" * 64,
        "published_by": uuid4(),
    }

    db_session.add_all(
        [
            AgentVersionModel(**version_data),
            AgentVersionModel(**version_data),
        ]
    )

    with pytest.raises(IntegrityError):
        await db_session.flush()

    await db_session.rollback()
