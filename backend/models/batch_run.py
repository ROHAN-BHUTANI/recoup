from __future__ import annotations

import datetime as dt

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


class BatchRun(Base):
    """
    Purpose: one reproducible batch execution (Phase 2 R/U). `strategy`
    distinguishes our system's own runs from baseline-strategy runs on the
    identical seeded batch (Phase 2 Section T) — e.g. "recoup_hybrid",
    "retry_everything", "fixed_schedule", "rules_only".
    """
    __tablename__ = "batch_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    seed: Mapped[int] = mapped_column(Integer)
    strategy: Mapped[str] = mapped_column(String(32), default="recoup_hybrid")
    started_at: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))
    completed_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
    case_count: Mapped[int] = mapped_column(Integer, default=0)
