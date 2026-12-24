from __future__ import annotations

from enum import StrEnum


class ModelStatus(StrEnum):
    ACTIVE = "active"
    DISABLED = "disabled"
    DEPRECATED = "deprecated"
