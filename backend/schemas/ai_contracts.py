"""
Structured-output contracts for the AI layer (Phase 2 Section Y).

These are the ONLY shapes an LLM (or the rules engine, for parity) is allowed
to produce. Anything that fails validation against these schemas is, by
definition, malformed output and is routed to the fallback path in
backend/policy_engine/engine.py — it never reaches a tool.

PolicyDecision, ToolExecution, and RecoveryOutcome are produced by
deterministic code (policy engine / tool layer / outcome handler), never by
the LLM — they're included here only as the shared typed contract between
those deterministic stages, not as something the AI proposes.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from backend.models.diagnosis import DiagnosisCategory, DiagnosisSource
from backend.models.intervention import InterventionAction
from backend.models.tool_execution import ToolResultStatus


class DiagnosisProposal(BaseModel):
    """Produced by the rules engine OR the LLM (source field disambiguates)."""
    recovery_case_id: int
    category: DiagnosisCategory
    confidence: float = Field(ge=0.0, le=1.0)
    rationale_summary: str = Field(max_length=240)
    source: DiagnosisSource


class InterventionProposal(BaseModel):
    """
    Produced by the LLM (or rules, for unambiguous cases). `action` is
    restricted to the closed InterventionAction enum — the LLM CANNOT
    invent a new action type; Pydantic enum validation enforces this
    structurally, not just by convention.
    """
    recovery_case_id: int
    action: InterventionAction
    rationale_summary: str = Field(max_length=240)


class PolicyDecisionResult(BaseModel):
    """Produced only by backend/policy_engine/engine.py — never by the LLM."""
    intervention_id: int | None  # None until the Intervention row is persisted
    approved: bool
    reason: str = Field(max_length=120)


class ToolExecutionResult(BaseModel):
    """Produced only by backend/tools/* — never by the LLM."""
    tool_name: str
    parameters: dict
    result_status: ToolResultStatus


class RecoveryOutcomeResult(BaseModel):
    """Produced only by the deterministic outcome handler — never by the LLM."""
    recovery_case_id: int
    recovered: bool
    amount: float
