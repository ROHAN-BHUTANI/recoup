from __future__ import annotations

from sqlalchemy import JSON, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


class BatchMetrics(Base):
    """
    Purpose: computed batch-level aggregates (Phase 2 R/T). Computed once by
    backend/evaluation/metrics.py after a batch completes; never hand-edited.
    breakdown_json holds the per-diagnosis-category breakdown plus the full
    set of Phase 2 Section T metrics (diagnosis accuracy, escalation
    accuracy, etc.) so the schema doesn't need a column per metric.
    """
    __tablename__ = "metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    batch_run_id: Mapped[int] = mapped_column(ForeignKey("batch_runs.id"))
    revenue_at_risk: Mapped[float] = mapped_column(Float)
    revenue_recovered: Mapped[float] = mapped_column(Float)
    recovery_rate: Mapped[float] = mapped_column(Float)
    breakdown_json: Mapped[dict] = mapped_column(JSON)
