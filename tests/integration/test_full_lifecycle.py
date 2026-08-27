"""
Proves the modules actually compose, not just that each imports cleanly.
Uses a disposable in-memory SQLite DB per test (see conftest.py).
"""
from backend.ai.provider import FakeProvider
from backend.audit.logger import record_event
from backend.models import BatchRun, Customer, Payment, RecoveryCase
from backend.models.audit_event import AuditEvent, AuditEventType
from backend.models.recovery_case import RecoveryState
from backend.policy_engine.engine import CaseContext, PolicyConfig, PolicyEngine
from backend.state_machine.machine import StateMachine
from backend.tools.registry import get_tool


def test_full_lifecycle_transient_failure_recovers(db_session):
    s = db_session
    provider = FakeProvider(seed=42)
    policy = PolicyEngine(PolicyConfig(max_retries=3, escalation_amount_threshold=5000.0))

    batch = BatchRun(seed=42, strategy="recoup_hybrid", case_count=1)
    s.add(batch)
    s.flush()
    cust = Customer(name="Test Customer", tenure_days=400, past_failure_count=1)
    s.add(cust)
    s.flush()
    pay = Payment(customer_id=cust.id, amount=850.0, instrument_type="card")
    s.add(pay)
    s.flush()
    case = RecoveryCase(
        payment_id=pay.id, batch_run_id=batch.id, state=RecoveryState.NEW, attempt_number=0
    )
    s.add(case)
    s.flush()

    case.state = StateMachine.transition(case.state, RecoveryState.RISK_DETECTED)
    record_event(s, case.id, AuditEventType.RISK_DETECTED, "Payment flagged as at-risk.")

    case.state = StateMachine.transition(case.state, RecoveryState.DIAGNOSING)
    diagnosis = provider.diagnose(case.id, "bank_timeout", context={})
    record_event(s, case.id, AuditEventType.DIAGNOSIS_MADE, diagnosis.rationale_summary)

    case.state = StateMachine.transition(case.state, RecoveryState.INTERVENTION_PROPOSED)
    intervention = provider.propose_intervention(case.id, diagnosis, context={})
    record_event(s, case.id, AuditEventType.INTERVENTION_PROPOSED, intervention.rationale_summary)

    case.state = StateMachine.transition(case.state, RecoveryState.POLICY_CHECK)
    ctx = CaseContext(
        amount=pay.amount, attempt_number=case.attempt_number, is_eligible=True,
        already_recovered=False, is_duplicate_event=False,
    )
    decision = policy.evaluate(intervention, ctx)
    assert decision.approved
    record_event(s, case.id, AuditEventType.POLICY_APPROVED, f"Policy approved: {decision.reason}")

    case.state = StateMachine.transition(case.state, RecoveryState.EXECUTING)
    tool = get_tool(intervention.action)
    result = tool.execute(case.id, {"simulated_success": True})
    record_event(s, case.id, AuditEventType.TOOL_INVOKED, f"Invoked {tool.name}")
    record_event(s, case.id, AuditEventType.TOOL_RESULT, f"Result: {result.result_status.value}")

    case.state = StateMachine.transition(case.state, RecoveryState.OUTCOME_RECEIVED)
    case.state = StateMachine.transition(case.state, RecoveryState.RECOVERED)
    record_event(s, case.id, AuditEventType.OUTCOME_RECORDED, "Case recovered.")
    s.flush()

    assert case.state == RecoveryState.RECOVERED
    events = (
        s.query(AuditEvent)
        .filter_by(recovery_case_id=case.id)
        .order_by(AuditEvent.id)
        .all()
    )
    # Full trail present, in order, nothing skipped -- this is the audit
    # completeness acceptance criterion (Phase 2 AH) exercised end to end.
    assert [e.event_type for e in events] == [
        AuditEventType.RISK_DETECTED,
        AuditEventType.DIAGNOSIS_MADE,
        AuditEventType.INTERVENTION_PROPOSED,
        AuditEventType.POLICY_APPROVED,
        AuditEventType.TOOL_INVOKED,
        AuditEventType.TOOL_RESULT,
        AuditEventType.OUTCOME_RECORDED,
    ]
