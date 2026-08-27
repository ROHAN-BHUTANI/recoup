from __future__ import annotations

import enum

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db import Base


class InterventionAction(str, enum.Enum):
    """
    Closed action taxonomy (Phase 2 Section P). This is the ONLY set of values
    the AI layer's InterventionProposal.action field may take. Any other value
    is malformed output by definition and is rejected before it ever reaches
    the policy engine or a tool — see backend/schemas/ai_contracts.py.
    """
    IMMEDIATE_RETRY = "immediate_retry"
    DELAYED_RETRY = "delayed_retry"
    ALT_METHOD_PROMPT = "alt_method_prompt"
    CUSTOMER_NOTIFICATION = "customer_notification"
    SUPPORT_ESCALATION = "support_escalation"
    NO_ACTION = "no_action"


class Intervention(Base):
    """
    Purpose: proposed action before policy check (Phase 2 R). Append-only.
    This row represents what the AI *proposed* — it has no authority on its
    own; backend/policy_engine/engine.py decides whether it is approved.
    """
    __tablename__ = "interventions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recovery_case_id: Mapped[int] = mapped_column(ForeignKey("recovery_cases.id"))
    action: Mapped[InterventionAction] = mapped_column(Enum(InterventionAction))
    rationale_summary: Mapped[str] = mapped_column(String(240))

    recovery_case: Mapped["RecoveryCase"] = relationship(back_populates="interventions")
