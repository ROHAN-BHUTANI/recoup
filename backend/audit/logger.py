from __future__ import annotations

from sqlalchemy.orm import Session

from backend.models.audit_event import AuditEvent, AuditEventType


def record_event(
    session: Session, recovery_case_id: int, event_type: AuditEventType, payload_summary: str
) -> AuditEvent:
    """
    The only sanctioned way to write to audit_events. payload_summary must be
    a concise, human-readable sentence (Constitution §11) -- callers should
    never pass raw model output or chain-of-thought here. Enforcing that at
    the type level (a plain str, not a "reasoning" object) is deliberate.
    """
    event = AuditEvent(
        recovery_case_id=recovery_case_id,
        event_type=event_type,
        payload_summary=payload_summary[:240],
    )
    session.add(event)
    session.flush()
    return event
