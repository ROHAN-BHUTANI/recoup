"""
Cases routes. Real implementation as of the frontend-integration checkpoint
-- these query the actual database. They correctly return empty results on
a fresh DB (no synthetic generator has run yet -- that's Milestone M1, not
this checkpoint) rather than fabricating anything. Escalation resolution is
a genuine write, going through the same StateMachine used everywhere else --
it is not a shortcut that bypasses it.
"""
from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.api.deps import get_db
from backend.audit.logger import record_event
from backend.models import (
    AuditEvent,
    Diagnosis,
    Escalation,
    Intervention,
    Payment,
    PolicyDecision,
    RecoveryCase,
    RecoveryOutcome,
    ToolExecution,
)
from backend.models.audit_event import AuditEventType
from backend.models.recovery_case import RecoveryState
from backend.schemas.api_contracts import (
    AuditEventOut,
    CaseDetail,
    CaseListResponse,
    CaseSummary,
    DiagnosisOut,
    EscalationOut,
    EscalationResolveRequest,
    InterventionOut,
    PolicyDecisionOut,
    RecoveryOutcomeOut,
    ToolExecutionOut,
)
from backend.state_machine.machine import IllegalStateTransition, StateMachine

router = APIRouter()


def _latest_diagnosis(db: Session, case_id: int) -> Diagnosis | None:
    return (
        db.execute(
            select(Diagnosis).where(Diagnosis.recovery_case_id == case_id).order_by(Diagnosis.id.desc())
        )
        .scalars()
        .first()
    )


def _latest_intervention(db: Session, case_id: int) -> Intervention | None:
    return (
        db.execute(
            select(Intervention).where(Intervention.recovery_case_id == case_id).order_by(Intervention.id.desc())
        )
        .scalars()
        .first()
    )


@router.get("", response_model=CaseListResponse)
def list_cases(
    state: RecoveryState | None = None,
    batch_id: int | None = None,
    db: Session = Depends(get_db),
) -> CaseListResponse:
    stmt = select(RecoveryCase)
    if state is not None:
        stmt = stmt.where(RecoveryCase.state == state)
    if batch_id is not None:
        stmt = stmt.where(RecoveryCase.batch_run_id == batch_id)
    cases = db.execute(stmt.order_by(RecoveryCase.id.desc())).scalars().all()

    summaries: list[CaseSummary] = []
    for case in cases:
        payment = db.get(Payment, case.payment_id)
        diagnosis = _latest_diagnosis(db, case.id)
        intervention = _latest_intervention(db, case.id)
        summaries.append(
            CaseSummary(
                case_id=case.id,
                state=case.state,
                amount=payment.amount if payment else 0.0,
                diagnosis_category=diagnosis.category if diagnosis else None,
                diagnosis_summary=diagnosis.rationale_summary if diagnosis else None,
                confidence=diagnosis.confidence if diagnosis else None,
                recommended_action=intervention.action if intervention else None,
                created_at=case.created_at,
            )
        )
    return CaseListResponse(cases=summaries, total=len(summaries))


@router.get("/{case_id}", response_model=CaseDetail)
def get_case(case_id: int, db: Session = Depends(get_db)) -> CaseDetail:
    case = db.get(RecoveryCase, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    payment = db.get(Payment, case.payment_id)

    diagnosis = _latest_diagnosis(db, case.id)
    intervention = _latest_intervention(db, case.id)
    policy_decision = None
    if intervention is not None:
        policy_decision = (
            db.execute(
                select(PolicyDecision)
                .where(PolicyDecision.intervention_id == intervention.id)
                .order_by(PolicyDecision.id.desc())
            )
            .scalars()
            .first()
        )
    tool_execution = None
    if policy_decision is not None:
        tool_execution = (
            db.execute(
                select(ToolExecution)
                .where(ToolExecution.policy_decision_id == policy_decision.id)
                .order_by(ToolExecution.id.desc())
            )
            .scalars()
            .first()
        )
    outcome = (
        db.execute(
            select(RecoveryOutcome)
            .where(RecoveryOutcome.recovery_case_id == case.id)
            .order_by(RecoveryOutcome.id.desc())
        )
        .scalars()
        .first()
    )
    events = (
        db.execute(select(AuditEvent).where(AuditEvent.recovery_case_id == case.id).order_by(AuditEvent.id))
        .scalars()
        .all()
    )

    return CaseDetail(
        case_id=case.id,
        state=case.state,
        amount=payment.amount if payment else 0.0,
        payment_id=case.payment_id,
        attempt_number=case.attempt_number,
        created_at=case.created_at,
        latest_diagnosis=DiagnosisOut(
            category=diagnosis.category,
            confidence=diagnosis.confidence,
            rationale_summary=diagnosis.rationale_summary,
            source=diagnosis.source.value,
        )
        if diagnosis
        else None,
        latest_intervention=InterventionOut(
            action=intervention.action, rationale_summary=intervention.rationale_summary
        )
        if intervention
        else None,
        latest_policy_decision=PolicyDecisionOut(
            approved=policy_decision.approved, reason=policy_decision.reason
        )
        if policy_decision
        else None,
        latest_tool_execution=ToolExecutionOut(
            tool_name=tool_execution.tool_name, result_status=tool_execution.result_status.value
        )
        if tool_execution
        else None,
        latest_outcome=RecoveryOutcomeOut(
            recovered=outcome.recovered, amount=outcome.amount, timestamp=outcome.timestamp
        )
        if outcome
        else None,
        timeline=[
            AuditEventOut(event_type=e.event_type.value, payload_summary=e.payload_summary, timestamp=e.timestamp)
            for e in events
        ],
    )


@router.post("/{case_id}/escalations/{escalation_id}/resolve", response_model=EscalationOut)
def resolve_escalation(
    case_id: int,
    escalation_id: int,
    payload: EscalationResolveRequest,
    db: Session = Depends(get_db),
) -> EscalationOut:
    escalation = db.get(Escalation, escalation_id)
    if escalation is None or escalation.recovery_case_id != case_id:
        raise HTTPException(status_code=404, detail="Escalation not found for this case")
    if escalation.resolved_at is not None:
        raise HTTPException(status_code=409, detail="Escalation already resolved")
    if payload.resolution not in ("recovered", "written_off"):
        raise HTTPException(status_code=422, detail="resolution must be 'recovered' or 'written_off'")

    case = db.get(RecoveryCase, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")

    target_state = RecoveryState.RECOVERED if payload.resolution == "recovered" else RecoveryState.WRITTEN_OFF
    try:
        case.state = StateMachine.transition(case.state, target_state)
    except IllegalStateTransition as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    escalation.resolved_by = payload.resolved_by
    escalation.resolution = payload.resolution
    escalation.resolved_at = dt.datetime.now(dt.timezone.utc)

    record_event(
        db,
        case_id,
        AuditEventType.STATE_TRANSITION,
        f"Escalation resolved by {payload.resolved_by}: {payload.resolution}"
        + (f" -- {payload.note}" if payload.note else ""),
    )
    db.commit()

    return EscalationOut(
        escalation_id=escalation.id,
        case_id=case_id,
        amount=db.get(Payment, case.payment_id).amount if case.payment_id else 0.0,
        reason=escalation.reason,
        case_state=case.state,
        resolved=True,
        resolved_by=escalation.resolved_by,
        resolution=escalation.resolution,
        resolved_at=escalation.resolved_at,
    )
