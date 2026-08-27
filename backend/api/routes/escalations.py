"""
New route added during frontend integration: no list-escalations endpoint
existed before (only the case-scoped resolve action did). Real DB query,
no fabricated rows.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.api.deps import get_db
from backend.models import Escalation, Payment, RecoveryCase
from backend.schemas.api_contracts import EscalationListResponse, EscalationOut

router = APIRouter()


@router.get("", response_model=EscalationListResponse)
def list_escalations(resolved: bool | None = None, db: Session = Depends(get_db)) -> EscalationListResponse:
    stmt = select(Escalation)
    if resolved is not None:
        if resolved:
            stmt = stmt.where(Escalation.resolved_at.is_not(None))
        else:
            stmt = stmt.where(Escalation.resolved_at.is_(None))
    rows = db.execute(stmt.order_by(Escalation.id.desc())).scalars().all()

    out: list[EscalationOut] = []
    for esc in rows:
        case = db.get(RecoveryCase, esc.recovery_case_id)
        payment = db.get(Payment, case.payment_id) if case else None
        out.append(
            EscalationOut(
                escalation_id=esc.id,
                case_id=esc.recovery_case_id,
                amount=payment.amount if payment else 0.0,
                reason=esc.reason,
                case_state=case.state if case else None,
                resolved=esc.resolved_at is not None,
                resolved_by=esc.resolved_by,
                resolution=esc.resolution,
                resolved_at=esc.resolved_at,
            )
        )
    return EscalationListResponse(escalations=out, total=len(out))
