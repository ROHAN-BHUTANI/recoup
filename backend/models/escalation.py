from __future__ import annotations

import datetime as dt

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


class Escalation(Base):
    """
    Purpose: escalation record (Phase 2 R). Created when a case is escalated,
    updated once (and only once — see acceptance criteria in Phase 2 AH) when
    a human resolves it via the Escalation Queue screen.
    """
    __tablename__ = "escalations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recovery_case_id: Mapped[int] = mapped_column(ForeignKey("recovery_cases.id"))
    reason: Mapped[str] = mapped_column(String(120))
    resolved_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    resolution: Mapped[str | None] = mapped_column(String(20), nullable=True)  # "recovered"|"written_off"
    resolved_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
