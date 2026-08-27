from backend.models.intervention import InterventionAction
from backend.policy_engine.engine import CaseContext, PolicyConfig, PolicyEngine
from backend.schemas.ai_contracts import InterventionProposal

CONFIG = PolicyConfig(max_retries=3, escalation_amount_threshold=5000.0)


def make_engine() -> PolicyEngine:
    return PolicyEngine(CONFIG)


def make_proposal(action: InterventionAction) -> InterventionProposal:
    return InterventionProposal(recovery_case_id=1, action=action, rationale_summary="test")


def test_approves_first_retry_within_limits():
    engine = make_engine()
    ctx = CaseContext(amount=500, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = engine.evaluate(make_proposal(InterventionAction.IMMEDIATE_RETRY), ctx)
    assert decision.approved is True


def test_rejects_retry_past_max_attempts():
    engine = make_engine()
    ctx = CaseContext(amount=500, attempt_number=3, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = engine.evaluate(make_proposal(InterventionAction.IMMEDIATE_RETRY), ctx)
    assert decision.approved is False
    assert decision.reason == "retry_limit_exceeded"


def test_rejects_high_value_auto_retry_forces_escalation_path():
    engine = make_engine()
    ctx = CaseContext(amount=7200, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = engine.evaluate(make_proposal(InterventionAction.DELAYED_RETRY), ctx)
    assert decision.approved is False
    assert decision.reason == "amount_exceeds_auto_threshold"


def test_high_value_support_escalation_itself_is_approved():
    """The escalation ACTION is always approvable -- only auto-retry is
    blocked above threshold. This proves the policy engine differentiates
    by action type, not just by amount."""
    engine = make_engine()
    ctx = CaseContext(amount=7200, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = engine.evaluate(make_proposal(InterventionAction.SUPPORT_ESCALATION), ctx)
    assert decision.approved is True


def test_rejects_duplicate_event():
    engine = make_engine()
    ctx = CaseContext(amount=500, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=True)
    decision = engine.evaluate(make_proposal(InterventionAction.IMMEDIATE_RETRY), ctx)
    assert decision.approved is False
    assert decision.reason == "duplicate_event_ignored"


def test_rejects_already_recovered_case():
    engine = make_engine()
    ctx = CaseContext(amount=500, attempt_number=1, is_eligible=True,
                       already_recovered=True, is_duplicate_event=False)
    decision = engine.evaluate(make_proposal(InterventionAction.IMMEDIATE_RETRY), ctx)
    assert decision.approved is False
    assert decision.reason == "already_recovered"


def test_rejects_ineligible_transaction():
    engine = make_engine()
    ctx = CaseContext(amount=500, attempt_number=0, is_eligible=False,
                       already_recovered=False, is_duplicate_event=False)
    decision = engine.evaluate(make_proposal(InterventionAction.IMMEDIATE_RETRY), ctx)
    assert decision.approved is False
    assert decision.reason == "ineligible_transaction_state"


def test_malformed_ai_output_none_proposal_never_defaults_to_approval():
    """The single most important guardrail test: a missing/invalid AI
    proposal must NEVER be silently treated as permission to act."""
    engine = make_engine()
    ctx = CaseContext(amount=500, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = engine.evaluate(None, ctx)
    assert decision.approved is False
    assert decision.reason == "ai_output_unavailable_or_invalid"


def test_no_action_and_notification_are_not_gated_by_retry_limit():
    engine = make_engine()
    ctx = CaseContext(amount=500, attempt_number=99, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = engine.evaluate(make_proposal(InterventionAction.NO_ACTION), ctx)
    assert decision.approved is True
