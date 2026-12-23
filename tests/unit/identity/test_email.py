import pytest

from agent_fabric.core.identity import Email


def test_email_is_normalized() -> None:
    email = Email("  USER@Example.COM  ")

    assert email.value == "user@example.com"


def test_email_is_immutable() -> None:
    email = Email("user@example.com")

    with pytest.raises(AttributeError):
        email.value = "other@example.com"  # type: ignore[misc]


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "userexample.com",
        "@example.com",
        "user@",
        "user@example",
        "user@@example.com",
        "user name@example.com",
    ],
)
def test_invalid_email_is_rejected(value: str) -> None:
    with pytest.raises(ValueError):
        Email(value)


def test_email_rejects_address_longer_than_254_characters() -> None:
    value = f"{'a' * 245}@example.com"

    with pytest.raises(ValueError, match="254 characters"):
        Email(value)
