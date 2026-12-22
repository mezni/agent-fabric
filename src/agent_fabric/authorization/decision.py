from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum


class DecisionEffect(StrEnum):
    PERMIT = "permit"
    DENY = "deny"
    NOT_APPLICABLE = "not_applicable"
    INDETERMINATE = "indeterminate"


@dataclass(frozen=True, slots=True)
class AuthorizationDecision:
    effect: DecisionEffect
    reason: str
    permission: str
    evaluated_at: datetime
    policy_id: str | None = None

    @property
    def allowed(self) -> bool:
        return self.effect is DecisionEffect.PERMIT

    @classmethod
    def deny(cls, permission: str, reason: str, effect: DecisionEffect = DecisionEffect.DENY):
        return cls(effect, reason, permission, datetime.now(timezone.utc))
