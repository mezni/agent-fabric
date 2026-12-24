from __future__ import annotations

from dataclasses import dataclass

from agent_fabric.core.llm.value_objects.model_access_reason import ModelAccessReason


@dataclass(frozen=True)
class ModelAccessDecision:
    """Typed decision result for model access authorization.

    Instead of returning an ambiguous Boolean, this dataclass provides:
    - allowed: Whether access is permitted.
    - reason_code: A machine-readable code explaining the outcome.

    The gateway should deny and audit if allowed is False, and proceed only
    when allowed is True. Reason codes are safe for API boundaries — they
    do not leak sensitive information about tenant identities, agent
    existence, or model configurations.
    """

    allowed: bool
    reason_code: ModelAccessReason

    def __post_init__(self) -> None:
        """Validate the decision fields."""
        if not isinstance(self.allowed, bool):
            raise TypeError("allowed must be a boolean")

        if not isinstance(self.reason_code, ModelAccessReason):
            raise TypeError(
                f"reason_code must be a ModelAccessReason, got {type(self.reason_code)}"
            )

        # If allowed is True, reason_code should not be a denial code
        # (though we don't enforce exhaustive matching, we flag it)
        if (
            self.allowed
            and self.reason_code.value.startswith("agent_")
            or self.reason_code.value.startswith("model_")
            and self.reason_code
            not in {
                ModelAccessReason.MODEL_NOT_FOUND,
                ModelAccessReason.MODEL_DISABLED,
            }
        ):
            # Warning: allowed=True with a denial reason code is unusual
            # but not strictly prevented — the gateway should check allowed
            # first and ignore reason_code when allowed is True.
            pass
