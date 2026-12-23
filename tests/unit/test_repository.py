from unittest.mock import AsyncMock, MagicMock
from uuid import UUID, uuid4

import pytest
from sqlalchemy import Uuid
from sqlalchemy.orm import Mapped, mapped_column

from agent_fabric.adapters.persistence.postgres.base import Base
from agent_fabric.adapters.persistence.postgres.repositories import (
    SQLAlchemyRepository,
)
from agent_fabric.core.ports import Repository


class ExampleModel(Base):
    """Test-only mapped model; not a production domain entity."""

    __tablename__ = "test_repository_entities"

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
    )


@pytest.fixture
def session() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def repository(
    session: AsyncMock,
) -> SQLAlchemyRepository[ExampleModel, UUID]:
    return SQLAlchemyRepository(
        session=session,
        model=ExampleModel,
    )


@pytest.mark.asyncio
async def test_get_by_id_returns_entity(
    session: AsyncMock,
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    entity_id = uuid4()
    expected = ExampleModel(id=entity_id)
    session.get.return_value = expected

    result = await repository.get_by_id(entity_id)

    assert result is expected
    session.get.assert_awaited_once_with(ExampleModel, entity_id)


@pytest.mark.asyncio
async def test_get_by_id_returns_none_when_missing(
    session: AsyncMock,
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    entity_id = uuid4()
    session.get.return_value = None

    result = await repository.get_by_id(entity_id)

    assert result is None
    session.get.assert_awaited_once_with(ExampleModel, entity_id)


@pytest.mark.asyncio
async def test_add_registers_entity_with_session(
    session: AsyncMock,
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    entity = ExampleModel(id=uuid4())

    await repository.add(entity)

    session.add.assert_called_once_with(entity)


@pytest.mark.asyncio
async def test_delete_removes_entity_from_session(
    session: AsyncMock,
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    entity = ExampleModel(id=uuid4())

    await repository.delete(entity)

    session.delete.assert_awaited_once_with(entity)


@pytest.mark.asyncio
async def test_list_returns_entities(
    session: AsyncMock,
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    entities = [
        ExampleModel(id=uuid4()),
        ExampleModel(id=uuid4()),
    ]

    result_proxy = MagicMock()
    result_proxy.all.return_value = entities
    session.scalars.return_value = result_proxy

    result = await repository.list(offset=0, limit=10)

    assert result == entities
    session.scalars.assert_awaited_once()


@pytest.mark.asyncio
async def test_list_rejects_negative_offset(
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    with pytest.raises(ValueError, match="offset cannot be negative"):
        await repository.list(offset=-1)


@pytest.mark.asyncio
async def test_list_rejects_invalid_limit(
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    with pytest.raises(ValueError, match="limit must be between 1 and 500"):
        await repository.list(limit=501)


def test_sqlalchemy_repository_implements_repository_contract(
    repository: SQLAlchemyRepository[ExampleModel, UUID],
) -> None:
    assert isinstance(repository, Repository)
