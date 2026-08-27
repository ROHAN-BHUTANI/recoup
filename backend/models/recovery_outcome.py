from __future__ import annotations

import datetime as dt

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


class RecoveryOutcome(Base):
    """
    Purpose: final result of an executed intervention (Phase 2 R).
    One row per execution cycle — a case that retries multiple times
    accumulates multiple outcome rows, one per attempt.
    """
    __tablename__ = "recovery_outcomes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recovery_case_id: Mapped[int] = mapped_column(ForeignKey("recovery_cases.id"))
    recovered: Mapped[bool] = mapped_column(Boolean)
    amount: Mapped[float] = mapped_column(Float)
    timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))

    recovery_case: Mapped["RecoveryCase"] = relationship(back_populates="outcomes")
