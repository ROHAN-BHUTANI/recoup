from __future__ import annotations

import enum

from sqlalchemy import JSON, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


class ToolResultStatus(str, enum.Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    TIMEOUT = "timeout"


class ToolExecution(Base):
    """
    Purpose: record of actual tool invocation (Phase 2 R). Immutable.
    Exists only for policy_decisions where approved=True — a ToolExecution
    row with no corresponding approved PolicyDecision would itself be a
    structural violation the guardrail test suite checks for.
    """
    __tablename__ = "tool_executions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_decision_id: Mapped[int] = mapped_column(ForeignKey("policy_decisions.id"))
    tool_name: Mapped[str] = mapped_column(String(64))
    parameters: Mapped[dict] = mapped_column(JSON)
    result_status: Mapped[ToolResultStatus] = mapped_column(Enum(ToolResultStatus))
