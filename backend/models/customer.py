from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


class Customer(Base):
    """
    Purpose: identity + history context used by diagnosis/decision (Phase 2 R).
    Lifecycle: static per batch (synthetic customers are generated once per
    batch_run and not mutated during processing).
    """
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    tenure_days: Mapped[int] = mapped_column(Integer)
    past_failure_count: Mapped[int] = mapped_column(Integer, default=0)

    payments: Mapped[list["Payment"]] = relationship(back_populates="customer")
