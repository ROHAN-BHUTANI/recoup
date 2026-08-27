/**
 * Mirrors backend/schemas/api_contracts.py field-for-field. If a field is
 * added/removed there, it must be updated here -- there is deliberately no
 * codegen step yet, so this file is the manually-maintained contract
 * boundary. Enums are typed as string unions matching the backend enums
 * exactly (backend/models/*.py).
 */

export type RecoveryState =
  | "NEW"
  | "RISK_DETECTED"
  | "DIAGNOSING"
  | "INTERVENTION_PROPOSED"
  | "POLICY_CHECK"
  | "EXECUTING"
  | "OUTCOME_RECEIVED"
  | "RECOVERED"
  | "STOPPED"
  | "ESCALATED"
  | "WRITTEN_OFF";

export type DiagnosisCategory =
  | "transient_network"
  | "bank_timeout"
  | "insufficient_funds"
  | "expired_instrument"
  | "soft_risk_decline"
  | "hard_decline"
  | "ambiguous";

export type InterventionAction =
  | "immediate_retry"
  | "delayed_retry"
  | "alt_method_prompt"
  | "customer_notification"
  | "support_escalation"
  | "no_action";

export interface CaseSummary {
  case_id: number;
  state: RecoveryState;
  amount: number;
  diagnosis_category: DiagnosisCategory | null;
  diagnosis_summary: string | null;
  confidence: number | null;
  recommended_action: InterventionAction | null;
  created_at: string;
}

export interface CaseListResponse {
  cases: CaseSummary[];
  total: number;
}

export interface AuditEventOut {
  event_type: string;
  payload_summary: string;
  timestamp: string;
}

export interface DiagnosisOut {
  category: DiagnosisCategory;
  confidence: number;
  rationale_summary: string;
  source: string;
}

export interface InterventionOut {
  action: InterventionAction;
  rationale_summary: string;
}

export interface PolicyDecisionOut {
  approved: boolean;
  reason: string;
}

export interface ToolExecutionOut {
  tool_name: string;
  result_status: string;
}

export interface RecoveryOutcomeOut {
  recovered: boolean;
  amount: number;
  timestamp: string;
}

export interface CaseDetail {
  case_id: number;
  state: RecoveryState;
  amount: number;
  payment_id: number;
  attempt_number: number;
  created_at: string;
  latest_diagnosis: DiagnosisOut | null;
  latest_intervention: InterventionOut | null;
  latest_policy_decision: PolicyDecisionOut | null;
  latest_tool_execution: ToolExecutionOut | null;
  latest_outcome: RecoveryOutcomeOut | null;
  timeline: AuditEventOut[];
}

export interface EscalationOut {
  escalation_id: number;
  case_id: number;
  amount: number;
  reason: string;
  case_state: RecoveryState | null;
  resolved: boolean;
  resolved_by: string | null;
  resolution: string | null;
  resolved_at: string | null;
}

export interface EscalationListResponse {
  escalations: EscalationOut[];
  total: number;
}

export interface RecoveryFlowStageCounts {
  counts: Record<string, number>;
}

export interface OpportunityOut {
  case_id: number;
  amount: number;
  diagnosis_category: DiagnosisCategory | null;
  diagnosis_summary: string | null;
  confidence: number | null;
  recommended_action: InterventionAction | null;
  state: RecoveryState;
}

export interface DashboardSummaryResponse {
  revenue_at_risk: number;
  revenue_recovered: number;
  recovery_rate: number;
  cases_recovered: number;
  cases_flagged: number;
  flow: RecoveryFlowStageCounts;
  top_opportunities: OpportunityOut[];
}

export interface EvaluationStrategyResult {
  strategy: string;
  recovery_rate: number;
  revenue_recovered: number;
  unnecessary_intervention_rate: number;
}

export interface EvaluationResponse {
  available: boolean;
  reason: string | null;
  batch_id: number | null;
  seed: number | null;
  case_count: number | null;
  revenue_at_risk: number | null;
  strategies: EvaluationStrategyResult[] | null;
}

export interface AuditEventFeedItem {
  case_id: number;
  event_type: string;
  payload_summary: string;
  timestamp: string;
}

export interface AuditEventFeedResponse {
  events: AuditEventFeedItem[];
  total: number;
}

export interface EscalationResolveRequest {
  resolved_by: string;
  resolution: "recovered" | "written_off";
  note?: string;
}
