from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Email:
    """
    Normalized email address value object.

    This performs basic application-level validation.
    Database uniqueness and identity-provider verification
    are handled separately.
    """

    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()

        if not normalized:
            raise ValueError("Email cannot be empty")

        if len(normalized) > 254:
            raise ValueError("Email cannot exceed 254 characters")

        if normalized.count("@") != 1:
            raise ValueError("Email must contain exactly one @")

        local_part, domain = normalized.split("@")

        if not local_part or not domain:
            raise ValueError("Email must contain a local part and domain")

        if any(character.isspace() for character in normalized):
            raise ValueError("Email cannot contain whitespace")

        if "." not in domain:
            raise ValueError("Email domain must contain a dot")

        if domain.startswith(".") or domain.endswith("."):
            raise ValueError("Email domain is invalid")

        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
