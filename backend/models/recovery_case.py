from __future__ import annotations

import datetime as dt
import enum

from sqlalchemy import DateTime, Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


class RecoveryState(str, enum.Enum):
    """
    Phase 2 Section Q state machine. This enum is the single source of truth
    for legal states — backend/state_machine/machine.py enforces the
    transition table between them; nothing else in the codebase should
    hand-write a transition.
    """
    NEW = "NEW"
    RISK_DETECTED = "RISK_DETECTED"
    DIAGNOSING = "DIAGNOSING"
    INTERVENTION_PROPOSED = "INTERVENTION_PROPOSED"
    POLICY_CHECK = "POLICY_CHECK"
    EXECUTING = "EXECUTING"
    OUTCOME_RECEIVED = "OUTCOME_RECEIVED"
    RECOVERED = "RECOVERED"                # terminal
    STOPPED = "STOPPED"                    # terminal
    ESCALATED = "ESCALATED"                # terminal from the agent's perspective
    WRITTEN_OFF = "WRITTEN_OFF"            # terminal


TERMINAL_STATES = frozenset(
    {RecoveryState.RECOVERED, RecoveryState.STOPPED, RecoveryState.WRITTEN_OFF}
)
# NOTE: ESCALATED is terminal from the *agent's* perspective (per Phase 2 Q) but
# can still transition to RECOVERED or WRITTEN_OFF via human resolution — see
# backend/state_machine/machine.py for the exact allowed-transition table.


class RecoveryCase(Base):
    """
    Purpose: the case being tracked through the state machine (Phase 2 R).
    """
    __tablename__ = "recovery_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    payment_id: Mapped[int] = mapped_column(ForeignKey("payments.id"))
    batch_run_id: Mapped[int] = mapped_column(ForeignKey("batch_runs.id"))
    state: Mapped[RecoveryState] = mapped_column(
        Enum(RecoveryState), default=RecoveryState.NEW
    )
    attempt_number: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime, default=lambda: dt.datetime.now(dt.timezone.utc), onupdate=lambda: dt.datetime.now(dt.timezone.utc)
    )

    diagnoses: Mapped[list["Diagnosis"]] = relationship(back_populates="recovery_case")
    interventions: Mapped[list["Intervention"]] = relationship(back_populates="recovery_case")
    outcomes: Mapped[list["RecoveryOutcome"]] = relationship(back_populates="recovery_case")
    audit_events: Mapped[list["AuditEvent"]] = relationship(back_populates="recovery_case")
