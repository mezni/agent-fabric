from datetime import UTC, datetime

import pytest

from agent_fabric.core.identity import Email, User, UserStatus


def test_user_is_created_with_pending_status() -> None:
    user = User(
        email=Email("user@example.com"),
        display_name="Test User",
    )

    assert user.status == UserStatus.PENDING
    assert user.email.value == "user@example.com"
    assert user.display_name == "Test User"


def test_user_normalizes_display_name() -> None:
    user = User(
        email=Email("user@example.com"),
        display_name="  Test User  ",
    )

    assert user.display_name == "Test User"


def test_user_rejects_empty_display_name() -> None:
    with pytest.raises(ValueError, match="Display name cannot be empty"):
        User(
            email=Email("user@example.com"),
            display_name=" ",
        )


def test_user_rejects_long_display_name() -> None:
    with pytest.raises(ValueError, match="150 characters"):
        User(
            email=Email("user@example.com"),
            display_name="A" * 151,
        )


def test_user_activation() -> None:
    user = User(
        email=Email("user@example.com"),
        display_name="Test User",
    )

    user.activate()

    assert user.status == UserStatus.ACTIVE


def test_user_can_be_disabled() -> None:
    user = User(
        email=Email("user@example.com"),
        display_name="Test User",
    )

    user.activate()
    user.disable()

    assert user.status == UserStatus.DISABLED


def test_user_email_can_be_updated() -> None:
    user = User(
        email=Email("user@example.com"),
        display_name="Test User",
    )

    user.update_email(Email("new@example.com"))

    assert user.email.value == "new@example.com"


def test_user_display_name_can_be_updated() -> None:
    user = User(
        email=Email("user@example.com"),
        display_name="Test User",
    )

    user.update_display_name("Updated User")

    assert user.display_name == "Updated User"


def test_user_update_changes_updated_at() -> None:
    user = User(
        email=Email("user@example.com"),
        display_name="Test User",
    )
    previous_updated_at = user.updated_at

    user.update_display_name("Updated User")

    assert user.updated_at >= previous_updated_at


def test_user_rejects_naive_timestamps() -> None:
    naive_timestamp = datetime(2026, 12, 22)

    with pytest.raises(ValueError, match="timezone-aware"):
        User(
            email=Email("user@example.com"),
            display_name="Test User",
            created_at=naive_timestamp,
        )
