/**
 * Centralized so no component hand-rolls its own currency/date formatting.
 * Currency is always INR -- the Stitch source inconsistently mixed ₹ and $
 * across screens (documented in docs/frontend-integration-audit.md); ₹ is
 * the correct one, matching Payment.currency's backend default.
 */

const inrFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 2,
});

export function formatCurrency(amount: number): string {
  return inrFormatter.format(amount);
}

export function formatPercent(fraction: number, digits = 1): string {
  return `${(fraction * 100).toFixed(digits)}%`;
}

export function formatTimestamp(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

export function formatCaseId(caseId: number): string {
  return `RC-${String(caseId).padStart(4, "0")}`;
}

const STATE_LABELS: Record<string, string> = {
  NEW: "New",
  RISK_DETECTED: "Risk Detected",
  DIAGNOSING: "Diagnosing",
  INTERVENTION_PROPOSED: "Intervention Proposed",
  POLICY_CHECK: "Policy Check",
  EXECUTING: "Executing",
  OUTCOME_RECEIVED: "Outcome Received",
  RECOVERED: "Recovered",
  STOPPED: "Stopped",
  ESCALATED: "Escalated",
  WRITTEN_OFF: "Written Off",
};

export function formatState(state: string): string {
  return STATE_LABELS[state] ?? state;
}

const DIAGNOSIS_LABELS: Record<string, string> = {
  transient_network: "Transient Network",
  bank_timeout: "Bank Timeout",
  insufficient_funds: "Insufficient Funds",
  expired_instrument: "Expired Instrument",
  soft_risk_decline: "Soft Risk Decline",
  hard_decline: "Hard Decline",
  ambiguous: "Ambiguous",
};

export function formatDiagnosisCategory(category: string): string {
  return DIAGNOSIS_LABELS[category] ?? category;
}

const ACTION_LABELS: Record<string, string> = {
  immediate_retry: "Immediate Retry",
  delayed_retry: "Delayed Retry",
  alt_method_prompt: "Alternate Method Prompt",
  customer_notification: "Customer Notification",
  support_escalation: "Support Escalation",
  no_action: "No Action (Write-off)",
};

export function formatAction(action: string): string {
  return ACTION_LABELS[action] ?? action;
}

const EVENT_TYPE_LABELS: Record<string, string> = {
  RISK_DETECTED: "Risk Detected",
  DIAGNOSIS_MADE: "Diagnosis Made",
  INTERVENTION_PROPOSED: "Intervention Proposed",
  POLICY_APPROVED: "Policy Approved",
  POLICY_REJECTED: "Policy Rejected",
  TOOL_INVOKED: "Tool Invoked",
  TOOL_RESULT: "Tool Result",
  OUTCOME_RECORDED: "Outcome Recorded",
  ESCALATED: "Escalated",
  STATE_TRANSITION: "State Transition",
};

export function formatEventType(eventType: string): string {
  return EVENT_TYPE_LABELS[eventType] ?? eventType;
}
