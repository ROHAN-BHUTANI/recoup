from __future__ import annotations

import datetime as dt

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


class FailureEvent(Base):
    """
    Purpose: raw ingested failure signal (Phase 2 R). Immutable once ingested —
    this is the untouched input the detection/diagnosis stages read from.
    """
    __tablename__ = "failure_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    payment_attempt_id: Mapped[int] = mapped_column(ForeignKey("payment_attempts.id"))
    raw_reason: Mapped[str] = mapped_column(String(256))
    timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))
