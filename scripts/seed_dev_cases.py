"""
scripts/seed_dev_cases.py

DEV/VERIFICATION UTILITY ONLY -- this is NOT Milestone M1's synthetic batch
generator. It exists solely so the frontend integration checkpoint has real
rows to render while M1 (seeded batch generation with preserved ground
truth, adversarial cases, etc. -- Phase 2 Section S) remains unbuilt.

Every row it creates goes through the same real, tested Phase 3 pipeline
used by tests/integration/test_full_lifecycle.py: FakeProvider -> Policy
Engine -> StateMachine -> Tool -> Outcome -> Audit. Nothing here is a
hardcoded API/frontend value -- it is real (if small and manually
constructed) data sitting in the real database, queried by the real
endpoints added in this checkpoint.

Usage:
    PYTHONPATH=. python3 scripts/seed_dev_cases.py
"""
from __future__ import annotations

from backend.ai.provider import FakeProvider
from backend.audit.logger import record_event
from backend.db import create_all_tables, get_session
from backend.models import BatchRun, Customer, Escalation, Payment, RecoveryCase
from backend.models.audit_event import AuditEventType
from backend.models.recovery_case import RecoveryState
from backend.policy_engine.engine import CaseContext, PolicyConfig, PolicyEngine
from backend.state_machine.machine import StateMachine
from backend.tools.registry import get_tool

PROVIDER = FakeProvider(seed=42)
POLICY = PolicyEngine(PolicyConfig(max_retries=3, escalation_amount_threshold=5000.0))

# (customer name, tenure_days, amount, failure_code, simulated_success)
SEED_CASES = [
    ("Anjali Rao", 620, 850.0, "bank_timeout", True),
    ("Vikram Shah", 45, 1250.0, "network_drop", True),
    ("Priya Nair", 900, 3200.0, "card_expired", False),
    ("Karan Mehta", 12, 7200.0, "risk_soft_decline", None),  # -> escalated (amount threshold)
    ("Sana Iyer", 300, 450.0, "risk_hard_decline", None),    # -> written off (no_action)
]


def run_case(session, batch, name, tenure_days, amount, failure_code, simulated_success):
    cust = Customer(name=name, tenure_days=tenure_days, past_failure_count=0)
    session.add(cust)
    session.flush()
    pay = Payment(customer_id=cust.id, amount=amount, instrument_type="card")
    session.add(pay)
    session.flush()
    case = RecoveryCase(payment_id=pay.id, batch_run_id=batch.id, state=RecoveryState.NEW)
    session.add(case)
    session.flush()

    case.state = StateMachine.transition(case.state, RecoveryState.RISK_DETECTED)
    record_event(session, case.id, AuditEventType.RISK_DETECTED, f"Payment flagged at-risk ({failure_code}).")

    case.state = StateMachine.transition(case.state, RecoveryState.DIAGNOSING)
    diagnosis = PROVIDER.diagnose(case.id, failure_code, context={})
    record_event(session, case.id, AuditEventType.DIAGNOSIS_MADE, diagnosis.rationale_summary)
    session.add_all([])  # diagnosis is persisted via ORM below
    from backend.models import Diagnosis
    diag_row = Diagnosis(
        recovery_case_id=case.id, category=diagnosis.category,
        confidence=diagnosis.confidence, rationale_summary=diagnosis.rationale_summary,
        source=diagnosis.source,
    )
    session.add(diag_row)
    session.flush()

    case.state = StateMachine.transition(case.state, RecoveryState.INTERVENTION_PROPOSED)
    intervention = PROVIDER.propose_intervention(case.id, diagnosis, context={})
    record_event(session, case.id, AuditEventType.INTERVENTION_PROPOSED, intervention.rationale_summary)
    from backend.models import Intervention
    interv_row = Intervention(
        recovery_case_id=case.id, action=intervention.action,
        rationale_summary=intervention.rationale_summary,
    )
    session.add(interv_row)
    session.flush()

    case.state = StateMachine.transition(case.state, RecoveryState.POLICY_CHECK)
    ctx = CaseContext(amount=amount, attempt_number=case.attempt_number, is_eligible=True,
                       already_recovered=False, is_duplicate_event=False)
    decision = POLICY.evaluate(intervention, ctx)
    from backend.models import PolicyDecision
    pd_row = PolicyDecision(intervention_id=interv_row.id, approved=decision.approved, reason=decision.reason)
    session.add(pd_row)
    session.flush()

    if not decision.approved:
        record_event(session, case.id, AuditEventType.POLICY_REJECTED, f"Policy rejected: {decision.reason}")
        target = RecoveryState.ESCALATED if decision.reason == "amount_exceeds_auto_threshold" else RecoveryState.STOPPED
        case.state = StateMachine.transition(case.state, target)
        if target == RecoveryState.ESCALATED:
            record_event(session, case.id, AuditEventType.ESCALATED, f"Escalated: {decision.reason}")
            session.add(Escalation(recovery_case_id=case.id, reason=decision.reason))
        session.flush()
        return

    record_event(session, case.id, AuditEventType.POLICY_APPROVED, f"Policy approved: {decision.reason}")
    case.state = StateMachine.transition(case.state, RecoveryState.EXECUTING)
    tool = get_tool(intervention.action)
    sim_success = simulated_success if simulated_success is not None else False
    result = tool.execute(case.id, {"simulated_success": sim_success})
    from backend.models import ToolExecution
    te_row = ToolExecution(
        policy_decision_id=pd_row.id, tool_name=tool.name, parameters={"simulated_success": sim_success},
        result_status=result.result_status,
    )
    session.add(te_row)
    record_event(session, case.id, AuditEventType.TOOL_INVOKED, f"Invoked {tool.name}")
    record_event(session, case.id, AuditEventType.TOOL_RESULT, f"Result: {result.result_status.value}")

    case.state = StateMachine.transition(case.state, RecoveryState.OUTCOME_RECEIVED)
    tool_succeeded = result.result_status.value == "success"

    # Outcome semantics depend on WHICH action ran (Phase 2 Section P/Q) --
    # "tool succeeded" does not mean the same thing for every action. This
    # branching is what the earlier version of this script got wrong: it
    # treated every tool success as RECOVERED, including for
    # support_escalation and no_action, which are never a recovered outcome
    # by themselves.
    from backend.models import RecoveryOutcome
    from backend.models.intervention import InterventionAction

    if intervention.action == InterventionAction.SUPPORT_ESCALATION:
        # Escalation succeeding means "a human queue entry now exists," not
        # "money was recovered." Case goes to ESCALATED, awaiting a human
        # resolution via the escalation-resolve endpoint -- it is NOT given
        # a RecoveryOutcome here.
        record_event(session, case.id, AuditEventType.ESCALATED, "Routed to human support queue.")
        case.state = StateMachine.transition(case.state, RecoveryState.ESCALATED)
        session.add(Escalation(recovery_case_id=case.id, reason="support_escalation_action"))
    elif intervention.action == InterventionAction.NO_ACTION:
        # Deliberate write-off -- never RECOVERED. Per the existing (tested)
        # state machine transition table, WRITTEN_OFF is only reachable via
        # human resolution from ESCALATED, not directly from
        # OUTCOME_RECEIVED -- so an agent-initiated no_action lands in
        # STOPPED (agent gave up), which is the correct existing terminal
        # state for this path. This was caught by the state machine itself
        # rejecting an illegal transition on the first script run -- fixed
        # here rather than loosening the (already tested) transition table.
        session.add(RecoveryOutcome(recovery_case_id=case.id, recovered=False, amount=0.0))
        case.state = StateMachine.transition(case.state, RecoveryState.STOPPED)
        record_event(session, case.id, AuditEventType.OUTCOME_RECORDED, "Outcome: terminal, no recovery attempted.")
    else:
        # immediate_retry / delayed_retry / alt_method_prompt: tool success
        # genuinely means the payment was recovered.
        session.add(
            RecoveryOutcome(recovery_case_id=case.id, recovered=tool_succeeded, amount=amount if tool_succeeded else 0.0)
        )
        target = RecoveryState.RECOVERED if tool_succeeded else RecoveryState.STOPPED
        case.state = StateMachine.transition(case.state, target)
        record_event(
            session, case.id, AuditEventType.OUTCOME_RECORDED,
            f"Outcome: {'recovered' if tool_succeeded else 'not recovered'}"
        )
    session.flush()


def main():
    create_all_tables()
    with get_session() as s:
        batch = BatchRun(seed=42, strategy="recoup_hybrid", case_count=len(SEED_CASES))
        s.add(batch)
        s.flush()
        for args in SEED_CASES:
            run_case(s, batch, *args)
        batch.case_count = len(SEED_CASES)
        s.flush()
        print(f"Seeded batch_run id={batch.id} with {len(SEED_CASES)} real (dev-only) cases.")


if __name__ == "__main__":
    main()
