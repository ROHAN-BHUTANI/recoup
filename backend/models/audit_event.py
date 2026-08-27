from __future__ import annotations

import datetime as dt
import enum

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


class AuditEventType(str, enum.Enum):
    RISK_DETECTED = "RISK_DETECTED"
    DIAGNOSIS_MADE = "DIAGNOSIS_MADE"
    INTERVENTION_PROPOSED = "INTERVENTION_PROPOSED"
    POLICY_APPROVED = "POLICY_APPROVED"
    POLICY_REJECTED = "POLICY_REJECTED"
    TOOL_INVOKED = "TOOL_INVOKED"
    TOOL_RESULT = "TOOL_RESULT"
    OUTCOME_RECORDED = "OUTCOME_RECORDED"
    ESCALATED = "ESCALATED"
    STATE_TRANSITION = "STATE_TRANSITION"


class AuditEvent(Base):
    """
    Purpose: the full append-only trail (Phase 2 R/V). This table is never
    updated or deleted from — only inserted into. payload_summary is a
    concise, human-readable sentence (e.g. "Classified as bank-timeout
    failure; retry approved, attempt 1 of 3") — never raw model reasoning.
    """
    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recovery_case_id: Mapped[int] = mapped_column(ForeignKey("recovery_cases.id"))
    event_type: Mapped[AuditEventType] = mapped_column(Enum(AuditEventType))
    payload_summary: Mapped[str] = mapped_column(String(240))
    timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))

    recovery_case: Mapped["RecoveryCase"] = relationship(back_populates="audit_events")
