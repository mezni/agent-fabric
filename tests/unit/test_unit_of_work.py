from unittest.mock import AsyncMock, MagicMock

import pytest

from agent_fabric.adapters.persistence.postgres.unit_of_work import (
    SQLAlchemyUnitOfWork,
)


@pytest.fixture
def session() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def unit_of_work(session: AsyncMock) -> SQLAlchemyUnitOfWork:
    return SQLAlchemyUnitOfWork(session)


@pytest.mark.asyncio
async def test_successful_transaction_commits_and_closes(
    session: AsyncMock,
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    async with unit_of_work:
        pass

    session.commit.assert_awaited_once()
    session.rollback.assert_not_awaited()
    session.close.assert_awaited_once()


@pytest.mark.asyncio
async def test_failed_transaction_rolls_back_and_closes(
    session: AsyncMock,
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    with pytest.raises(ValueError, match="operation failed"):
        async with unit_of_work:
            raise ValueError("operation failed")

    session.commit.assert_not_awaited()
    session.rollback.assert_awaited_once()
    session.close.assert_awaited_once()


@pytest.mark.asyncio
async def test_commit_failure_attempts_rollback(
    session: AsyncMock,
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    session.commit.side_effect = RuntimeError("commit failed")

    with pytest.raises(RuntimeError, match="commit failed"):
        async with unit_of_work:
            pass

    session.commit.assert_awaited_once()
    session.rollback.assert_awaited_once()
    session.close.assert_awaited_once()


@pytest.mark.asyncio
async def test_manual_commit_is_rejected_outside_transaction(
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    with pytest.raises(RuntimeError, match="Unit of Work is not active"):
        await unit_of_work.commit()


@pytest.mark.asyncio
async def test_manual_rollback_is_rejected_outside_transaction(
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    with pytest.raises(RuntimeError, match="Unit of Work is not active"):
        await unit_of_work.rollback()


@pytest.mark.asyncio
async def test_repository_requires_active_transaction(
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    with pytest.raises(RuntimeError, match="Unit of Work is not active"):
        unit_of_work.repository(MagicMock())


@pytest.mark.asyncio
async def test_repository_uses_unit_of_work_session(
    session: AsyncMock,
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    model = MagicMock()

    async with unit_of_work:
        repository = unit_of_work.repository(model)

        assert repository.session is session
        assert repository.model is model


@pytest.mark.asyncio
async def test_unit_of_work_cannot_be_entered_twice(
    unit_of_work: SQLAlchemyUnitOfWork,
) -> None:
    async with unit_of_work:
        with pytest.raises(
            RuntimeError,
            match="Unit of Work cannot be entered twice",
        ):
            await unit_of_work.__aenter__()
