from agent_fabric.authorization.decision import AuthorizationDecision, DecisionEffect


def test_only_explicit_permit_is_allowed():
    for effect in (DecisionEffect.DENY, DecisionEffect.NOT_APPLICABLE, DecisionEffect.INDETERMINATE):
        assert not AuthorizationDecision.deny("agent.read", "not granted", effect).allowed
