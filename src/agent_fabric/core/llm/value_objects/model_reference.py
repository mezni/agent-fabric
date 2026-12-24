from dataclasses import dataclass


@dataclass(frozen=True)
class ModelReference:
    """Logical model reference without provider credentials or endpoints."""

    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip()
        if not normalized:
            raise ValueError("Model reference cannot be empty")
        if len(normalized) > 128:
            raise ValueError("Model reference is too long (max 128 characters)")
        object.__setattr__(self, "value", normalized)
