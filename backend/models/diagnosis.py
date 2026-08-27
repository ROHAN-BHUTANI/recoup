from __future__ import annotations

import enum

from sqlalchemy import Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


class DiagnosisCategory(str, enum.Enum):
    """Closed enum — matches Phase 2 Section Y AI contract exactly."""
    TRANSIENT_NETWORK = "transient_network"
    BANK_TIMEOUT = "bank_timeout"
    INSUFFICIENT_FUNDS = "insufficient_funds"
    EXPIRED_INSTRUMENT = "expired_instrument"
    SOFT_RISK_DECLINE = "soft_risk_decline"
    HARD_DECLINE = "hard_decline"
    AMBIGUOUS = "ambiguous"


class DiagnosisSource(str, enum.Enum):
    RULES = "rules"
    LLM = "llm"


class Diagnosis(Base):
    """
    Purpose: root-cause classification per attempt (Phase 2 R). Append-only —
    one row per diagnosis cycle (a case may be re-diagnosed across retries).
    rationale_summary is a distilled, human-readable sentence only — never raw
    model chain-of-thought (Constitution §11, NFR-05).
    """
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recovery_case_id: Mapped[int] = mapped_column(ForeignKey("recovery_cases.id"))
    category: Mapped[DiagnosisCategory] = mapped_column(Enum(DiagnosisCategory))
    confidence: Mapped[float] = mapped_column(Float)
    rationale_summary: Mapped[str] = mapped_column(String(240))
    source: Mapped[DiagnosisSource] = mapped_column(Enum(DiagnosisSource))

    recovery_case: Mapped["RecoveryCase"] = relationship(back_populates="diagnoses")
