"""
New route added during frontend integration: no cross-case audit feed
existed before (only the per-case timeline embedded in GET /cases/{id}).
Real DB query, newest first, capped with a limit -- not a fabricated feed.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.api.deps import get_db
from backend.models import AuditEvent
from backend.schemas.api_contracts import AuditEventFeedItem, AuditEventFeedResponse

router = APIRouter()


@router.get("", response_model=AuditEventFeedResponse)
def list_audit_events(limit: int = 100, db: Session = Depends(get_db)) -> AuditEventFeedResponse:
    stmt = select(AuditEvent).order_by(AuditEvent.id.desc()).limit(min(limit, 500))
    rows = db.execute(stmt).scalars().all()
    items = [
        AuditEventFeedItem(
            case_id=e.recovery_case_id,
            event_type=e.event_type.value,
            payload_summary=e.payload_summary,
            timestamp=e.timestamp,
        )
        for e in rows
    ]
    return AuditEventFeedResponse(events=items, total=len(items))
