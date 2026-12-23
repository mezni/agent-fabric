from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PasswordHash:
    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise TypeError("Password hash must be a string.")

        if not self.value.startswith("$argon2id$v=19$"):
            raise ValueError("Only Argon2id password hashes are supported.")

        if len(self.value) > 1024:
            raise ValueError("Password hash is too long.")

    def __str__(self) -> str:
        return "[REDACTED PASSWORD HASH]"

    def __repr__(self) -> str:
        return "PasswordHash([REDACTED])"
