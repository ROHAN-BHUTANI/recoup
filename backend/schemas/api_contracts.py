"""
API request/response contracts (Phase 2 Section 12, extended during the
frontend-integration checkpoint). Extensions here are additive -- nothing
existing was removed or renamed, per the "smallest change that preserves
the approved architecture" instruction.
"""
from __future__ import annotations

import datetime as dt

from pydantic import BaseModel

from backend.models.diagnosis import DiagnosisCategory
from backend.models.intervention import InterventionAction
from backend.models.recovery_case import RecoveryState


class ErrorResponse(BaseModel):
    error_code: str
    message: str


class BatchCreateRequest(BaseModel):
    strategy: str = "recoup_hybrid"
    seed: int | None = None
    case_count: int = 50


class BatchCreateResponse(BaseModel):
    batch_id: int
    strategy: str
    seed: int
    case_count: int


class BatchMetricsResponse(BaseModel):
    batch_id: int
    revenue_at_risk: float
    revenue_recovered: float
    recovery_rate: float
    breakdown: dict


class CaseSummary(BaseModel):
    case_id: int
    state: RecoveryState
    amount: float
    diagnosis_category: DiagnosisCategory | None = None
    diagnosis_summary: str | None = None
    confidence: float | None = None
    recommended_action: InterventionAction | None = None
    created_at: dt.datetime


class CaseListResponse(BaseModel):
    cases: list[CaseSummary]
    total: int


class AuditEventOut(BaseModel):
    event_type: str
    payload_summary: str
    timestamp: dt.datetime


class AuditEventFeedItem(BaseModel):
    """
    Cross-case variant of AuditEventOut, for the Audit Trail screen (added
    during frontend integration -- no such feed existed before; only
    per-case timelines via GET /cases/{id}). Adds case_id so each row can
    link back to its case, per your requirement that case navigation work.
    """
    case_id: int
    event_type: str
    payload_summary: str
    timestamp: dt.datetime


class AuditEventFeedResponse(BaseModel):
    events: list[AuditEventFeedItem]
    total: int


class DiagnosisOut(BaseModel):
    category: DiagnosisCategory
    confidence: float
    rationale_summary: str
    source: str


class InterventionOut(BaseModel):
    action: InterventionAction
    rationale_summary: str


class PolicyDecisionOut(BaseModel):
    approved: bool
    reason: str


class ToolExecutionOut(BaseModel):
    tool_name: str
    result_status: str


class RecoveryOutcomeOut(BaseModel):
    recovered: bool
    amount: float
    timestamp: dt.datetime


class CaseDetail(BaseModel):
    """
    Extended during frontend integration: the original shape (case_id/
    state/amount/timeline) is preserved as a subset of these fields --
    nothing that existed before was removed, only added to.
    """
    case_id: int
    state: RecoveryState
    amount: float
    payment_id: int
    attempt_number: int
    created_at: dt.datetime
    latest_diagnosis: DiagnosisOut | None = None
    latest_intervention: InterventionOut | None = None
    latest_policy_decision: PolicyDecisionOut | None = None
    latest_tool_execution: ToolExecutionOut | None = None
    latest_outcome: RecoveryOutcomeOut | None = None
    timeline: list[AuditEventOut]


class EscalationResolveRequest(BaseModel):
    resolved_by: str
    resolution: str  # "recovered" | "written_off"
    note: str | None = None


class EscalationOut(BaseModel):
    escalation_id: int
    case_id: int
    amount: float
    reason: str
    case_state: RecoveryState | None = None
    resolved: bool
    resolved_by: str | None = None
    resolution: str | None = None
    resolved_at: dt.datetime | None = None


class EscalationListResponse(BaseModel):
    escalations: list[EscalationOut]
    total: int


class RecoveryFlowStageCounts(BaseModel):
    counts: dict[str, int]


class OpportunityOut(BaseModel):
    case_id: int
    amount: float
    diagnosis_category: DiagnosisCategory | None = None
    diagnosis_summary: str | None = None
    confidence: float | None = None
    recommended_action: InterventionAction | None = None
    state: RecoveryState


class DashboardSummaryResponse(BaseModel):
    revenue_at_risk: float
    revenue_recovered: float
    recovery_rate: float
    cases_recovered: int
    cases_flagged: int
    flow: RecoveryFlowStageCounts
    top_opportunities: list[OpportunityOut]


class StrategyMetrics(BaseModel):
    strategy: str
    recovery_rate: float
    revenue_recovered: float
    unnecessary_intervention_rate: float


class EvaluationResponse(BaseModel):
    available: bool
    reason: str | None = None
    batch_id: int | None = None
    seed: int | None = None
    case_count: int | None = None
    revenue_at_risk: float | None = None
    strategies: list[StrategyMetrics] | None = None
