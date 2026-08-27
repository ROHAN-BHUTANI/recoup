from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


class PolicyDecision(Base):
    """
    Purpose: result of policy engine evaluation (Phase 2 R). Immutable once
    written — this is the auditable record proving a human/judge that every
    action passed through the deterministic engine, not the LLM directly.
    """
    __tablename__ = "policy_decisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    intervention_id: Mapped[int] = mapped_column(ForeignKey("interventions.id"))
    approved: Mapped[bool] = mapped_column(Boolean)
    reason: Mapped[str] = mapped_column(String(120))
