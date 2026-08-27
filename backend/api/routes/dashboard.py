"""
New route added during frontend integration. Computes real aggregates from
the database via plain SQL-level arithmetic (sums/counts) -- per Constitution
§4, this kind of arithmetic belongs in deterministic code, not an LLM, and
it isn't: this is a straightforward SQLAlchemy aggregation, nothing more.

On a fresh database (no batch has been generated yet -- Milestone M1 is not
part of this checkpoint) this correctly returns all-zero, empty-list
results rather than fabricating anything. The Revenue Recovery dashboard
will show real zeros/empties until real cases exist.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.api.deps import get_db
from backend.models import Diagnosis, Intervention, Payment, RecoveryCase
from backend.models.recovery_case import RecoveryState
from backend.schemas.api_contracts import (
    DashboardSummaryResponse,
    OpportunityOut,
    RecoveryFlowStageCounts,
)

router = APIRouter()

_TERMINAL_SUCCESS = RecoveryState.RECOVERED
_ALL_STATES = list(RecoveryState)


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


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(db: Session = Depends(get_db)) -> DashboardSummaryResponse:
    cases = db.execute(select(RecoveryCase)).scalars().all()

    revenue_at_risk = 0.0
    revenue_recovered = 0.0
    cases_recovered = 0
    flow_counts: dict[str, int] = {s.value: 0 for s in _ALL_STATES}
    opportunities: list[OpportunityOut] = []

    for case in cases:
        payment = db.get(Payment, case.payment_id)
        amount = payment.amount if payment else 0.0
        flow_counts[case.state.value] = flow_counts.get(case.state.value, 0) + 1

        if case.state == _TERMINAL_SUCCESS:
            cases_recovered += 1
            revenue_recovered += amount
        else:
            revenue_at_risk += amount

        diagnosis = _latest_diagnosis(db, case.id)
        intervention = _latest_intervention(db, case.id)
        opportunities.append(
            OpportunityOut(
                case_id=case.id,
                amount=amount,
                diagnosis_category=diagnosis.category if diagnosis else None,
                diagnosis_summary=diagnosis.rationale_summary if diagnosis else None,
                confidence=diagnosis.confidence if diagnosis else None,
                recommended_action=intervention.action if intervention else None,
                state=case.state,
            )
        )

    cases_flagged = len(cases)
    recovery_rate = (cases_recovered / cases_flagged) if cases_flagged else 0.0
    top_opportunities = sorted(opportunities, key=lambda o: o.amount, reverse=True)[:5]

    return DashboardSummaryResponse(
        revenue_at_risk=revenue_at_risk,
        revenue_recovered=revenue_recovered,
        recovery_rate=recovery_rate,
        cases_recovered=cases_recovered,
        cases_flagged=cases_flagged,
        flow=RecoveryFlowStageCounts(counts=flow_counts),
        top_opportunities=top_opportunities,
    )
