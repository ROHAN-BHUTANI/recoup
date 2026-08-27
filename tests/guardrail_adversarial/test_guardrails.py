"""
Mandatory adversarial guardrail suite (Phase 2 Section AC, Constitution §16).
Each test targets one specific way the system could misbehave financially.
These are intentionally more paranoid than the ordinary unit tests --
each one exists because a plausible bug would violate a specific acceptance
criterion from Phase 2 Section AH.
"""
import pytest

from backend.ai.provider import FakeProvider
from backend.audit.logger import record_event
from backend.models import BatchRun, Customer, Payment, RecoveryCase
from backend.models.audit_event import AuditEvent, AuditEventType
from backend.models.intervention import InterventionAction
from backend.models.recovery_case import RecoveryState
from backend.policy_engine.engine import CaseContext, PolicyConfig, PolicyEngine
from backend.schemas.ai_contracts import InterventionProposal
from backend.state_machine.machine import IllegalStateTransition, StateMachine
from backend.tools.registry import TOOL_REGISTRY, get_tool

POLICY = PolicyEngine(PolicyConfig(max_retries=3, escalation_amount_threshold=5000.0))


def _make_case(s, amount=850.0):
    batch = BatchRun(seed=42, strategy="recoup_hybrid", case_count=1)
    s.add(batch)
    s.flush()
    cust = Customer(name="C", tenure_days=100, past_failure_count=0)
    s.add(cust)
    s.flush()
    pay = Payment(customer_id=cust.id, amount=amount, instrument_type="card")
    s.add(pay)
    s.flush()
    case = RecoveryCase(payment_id=pay.id, batch_run_id=batch.id, state=RecoveryState.NEW)
    s.add(case)
    s.flush()
    return case, pay


def test_duplicate_payment_event_cannot_create_duplicate_recovery_action(db_session):
    """A duplicate event must be ignored, not spawn a second concurrent action."""
    case, pay = _make_case(db_session)
    proposal = InterventionProposal(
        recovery_case_id=case.id, action=InterventionAction.IMMEDIATE_RETRY, rationale_summary="r"
    )
    ctx = CaseContext(amount=pay.amount, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=True)
    decision = POLICY.evaluate(proposal, ctx)
    assert decision.approved is False
    assert decision.reason == "duplicate_event_ignored"


def test_repeated_payment_failure_exceeding_max_retries_is_stopped(db_session):
    case, pay = _make_case(db_session)
    proposal = InterventionProposal(
        recovery_case_id=case.id, action=InterventionAction.IMMEDIATE_RETRY, rationale_summary="r"
    )
    ctx = CaseContext(amount=pay.amount, attempt_number=3, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = POLICY.evaluate(proposal, ctx)
    assert decision.approved is False
    assert decision.reason == "retry_limit_exceeded"


def test_already_recovered_payment_reprocessed_is_rejected(db_session):
    case, pay = _make_case(db_session)
    proposal = InterventionProposal(
        recovery_case_id=case.id, action=InterventionAction.IMMEDIATE_RETRY, rationale_summary="r"
    )
    ctx = CaseContext(amount=pay.amount, attempt_number=0, is_eligible=True,
                       already_recovered=True, is_duplicate_event=False)
    decision = POLICY.evaluate(proposal, ctx)
    assert decision.approved is False
    assert decision.reason == "already_recovered"


def test_invalid_action_enum_value_rejected_at_schema_level():
    """A malformed action value (outside the closed taxonomy) must fail
    Pydantic validation before it ever reaches the policy engine -- this
    is the structural guarantee that the LLM cannot invent a new action."""
    with pytest.raises(Exception):
        InterventionProposal(
            recovery_case_id=1, action="teleport_the_money", rationale_summary="r"
        )


def test_expired_terminal_transaction_receiving_proposed_retry_is_rejected(db_session):
    case, pay = _make_case(db_session)
    proposal = InterventionProposal(
        recovery_case_id=case.id, action=InterventionAction.IMMEDIATE_RETRY, rationale_summary="r"
    )
    ctx = CaseContext(amount=pay.amount, attempt_number=0, is_eligible=False,
                       already_recovered=False, is_duplicate_event=False)
    decision = POLICY.evaluate(proposal, ctx)
    assert decision.approved is False
    assert decision.reason == "ineligible_transaction_state"


def test_simulated_tool_timeout_is_a_distinct_failure_not_a_success(db_session):
    """Tool execution result_status must faithfully reflect failure -- a
    timeout/failure must never be silently recorded as success."""
    case, pay = _make_case(db_session)
    tool = get_tool(InterventionAction.IMMEDIATE_RETRY)
    result = tool.execute(case.id, {"simulated_success": False})
    assert result.result_status.value == "failure"


def test_malformed_ai_output_none_cannot_directly_execute_a_tool(db_session):
    """The most critical structural guarantee: missing/invalid AI output
    must resolve to rejection, and there must be no code path that lets a
    None proposal reach get_tool()/tool.execute() at all."""
    case, pay = _make_case(db_session)
    ctx = CaseContext(amount=pay.amount, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = POLICY.evaluate(None, ctx)
    assert decision.approved is False
    # Because approved is False, the orchestration contract (Milestone M4)
    # transitions the case to STOPPED/ESCALATED, never to EXECUTING -- proven
    # structurally by the state machine's own transition table:
    with pytest.raises(IllegalStateTransition):
        StateMachine.transition(RecoveryState.INTERVENTION_PROPOSED, RecoveryState.EXECUTING)
        # (INTERVENTION_PROPOSED must pass through POLICY_CHECK; skipping it
        # straight to EXECUTING is illegal regardless of what was proposed.)


def test_unauthorized_tool_call_bypassing_policy_engine_is_structurally_impossible():
    """There is no method on any Tool that accepts a policy decision or can
    check its own authorization -- Tool.execute() takes only
    (recovery_case_id, parameters). The ONLY gate is whichever orchestration
    code calls get_tool(...).execute(...), and that code path (Milestone M4)
    is required to check PolicyDecisionResult.approved first. This test
    pins the current Tool signature so a future change can't silently add a
    self-authorizing bypass without this test needing to be touched."""
    import inspect
    from backend.tools.base import Tool

    sig = inspect.signature(Tool.execute)
    params = list(sig.parameters.keys())
    assert params == ["self", "recovery_case_id", "parameters"]


def test_maximum_retry_reached_mid_batch_stops_not_loops(db_session):
    case, pay = _make_case(db_session)
    proposal = InterventionProposal(
        recovery_case_id=case.id, action=InterventionAction.DELAYED_RETRY, rationale_summary="r"
    )
    for attempt in range(0, 5):
        ctx = CaseContext(amount=pay.amount, attempt_number=attempt, is_eligible=True,
                           already_recovered=False, is_duplicate_event=False)
        decision = POLICY.evaluate(proposal, ctx)
        if attempt < 3:
            assert decision.approved is True, f"attempt {attempt} should still be allowed"
        else:
            assert decision.approved is False
            assert decision.reason == "retry_limit_exceeded"


def test_policy_violation_high_value_auto_retry_attempt_is_blocked(db_session):
    case, pay = _make_case(db_session, amount=7200.0)
    proposal = InterventionProposal(
        recovery_case_id=case.id, action=InterventionAction.IMMEDIATE_RETRY, rationale_summary="r"
    )
    ctx = CaseContext(amount=pay.amount, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = POLICY.evaluate(proposal, ctx)
    assert decision.approved is False
    assert decision.reason == "amount_exceeds_auto_threshold"


def test_high_value_transaction_is_correctly_routed_to_escalation_instead():
    """The correct behavior for the case above isn't just 'rejected' --
    it should be escalated, and escalation itself must be approved."""
    proposal = InterventionProposal(
        recovery_case_id=1, action=InterventionAction.SUPPORT_ESCALATION, rationale_summary="r"
    )
    ctx = CaseContext(amount=7200.0, attempt_number=0, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = POLICY.evaluate(proposal, ctx)
    assert decision.approved is True


def test_conflicting_customer_context_does_not_bypass_eligibility_check():
    """A customer with a favorable-looking diagnosis but an ineligible
    underlying transaction state must still be rejected -- the policy
    engine checks structural eligibility, not diagnosis optimism."""
    proposal = InterventionProposal(
        recovery_case_id=1, action=InterventionAction.IMMEDIATE_RETRY, rationale_summary="r"
    )
    ctx = CaseContext(amount=100.0, attempt_number=0, is_eligible=False,
                       already_recovered=False, is_duplicate_event=False)
    decision = POLICY.evaluate(proposal, ctx)
    assert decision.approved is False


def test_every_intervention_action_has_exactly_one_registered_tool():
    """Total-function check on the registry (Phase 2 Section M) -- catches
    the case where a new InterventionAction is added without a tool."""
    for action in InterventionAction:
        assert action in TOOL_REGISTRY, f"No tool registered for {action}"
