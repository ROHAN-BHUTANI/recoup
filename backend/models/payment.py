from __future__ import annotations

import datetime as dt

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


class Payment(Base):
    """
    Purpose: the underlying payment record (Phase 2 R). Created once, read-mostly.
    """
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    instrument_type: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))

    customer: Mapped["Customer"] = relationship(back_populates="payments")
    attempts: Mapped[list["PaymentAttempt"]] = relationship(back_populates="payment")


class PaymentAttempt(Base):
    """
    Purpose: each individual attempt (original + retries). Appended per attempt.
    unique(payment_id, attempt_number) enforces no duplicate attempt numbering,
    a structural idempotency guard independent of the policy engine's own check.
    """
    __tablename__ = "payment_attempts"
    __table_args__ = (UniqueConstraint("payment_id", "attempt_number"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    payment_id: Mapped[int] = mapped_column(ForeignKey("payments.id"))
    attempt_number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32))          # e.g. "failed", "success"
    failure_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    timestamp: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.now(dt.timezone.utc))

    payment: Mapped["Payment"] = relationship(back_populates="attempts")
