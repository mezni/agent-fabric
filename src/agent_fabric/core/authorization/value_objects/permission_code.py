import re
from dataclasses import dataclass


_PERMISSION_CODE_PATTERN = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$")


@dataclass(frozen=True, slots=True)
class PermissionCode:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()

        if not normalized:
            raise ValueError("Permission code cannot be empty.")

        if len(normalized) > 100:
            raise ValueError("Permission code cannot exceed 100 characters.")

        if not _PERMISSION_CODE_PATTERN.fullmatch(normalized):
            raise ValueError("Permission code must use the resource.action convention.")

        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
