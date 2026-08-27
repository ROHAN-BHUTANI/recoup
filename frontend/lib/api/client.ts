import { API_BASE_URL } from "@/lib/config/env";
import type {
  AuditEventFeedResponse,
  CaseDetail,
  CaseListResponse,
  DashboardSummaryResponse,
  EscalationListResponse,
  EscalationOut,
  EscalationResolveRequest,
  EvaluationResponse,
  RecoveryState,
} from "@/lib/types/api";

/**
 * Thrown for any non-2xx response. Components read `.status` and `.detail`
 * to render an honest ErrorState -- never swallowed, never papered over
 * with a fabricated fallback value.
 */
export class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(`API error ${status}: ${detail}`);
    this.status = status;
    this.detail = detail;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, "Could not reach the Recoup API. Is the backend running?");
  }

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      // response wasn't JSON -- keep statusText
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

export function getDashboardSummary(): Promise<DashboardSummaryResponse> {
  return request<DashboardSummaryResponse>("/dashboard/summary");
}

export function getCases(params?: {
  state?: RecoveryState;
  batch_id?: number;
}): Promise<CaseListResponse> {
  const qs = new URLSearchParams();
  if (params?.state) qs.set("state", params.state);
  if (params?.batch_id !== undefined) qs.set("batch_id", String(params.batch_id));
  const suffix = qs.toString() ? `?${qs.toString()}` : "";
  return request<CaseListResponse>(`/cases${suffix}`);
}

export function getCase(caseId: number): Promise<CaseDetail> {
  return request<CaseDetail>(`/cases/${caseId}`);
}

export function getEscalations(params?: { resolved?: boolean }): Promise<EscalationListResponse> {
  const qs = new URLSearchParams();
  if (params?.resolved !== undefined) qs.set("resolved", String(params.resolved));
  const suffix = qs.toString() ? `?${qs.toString()}` : "";
  return request<EscalationListResponse>(`/escalations${suffix}`);
}

export function resolveEscalation(
  caseId: number,
  escalationId: number,
  payload: EscalationResolveRequest
): Promise<EscalationOut> {
  return request<EscalationOut>(`/cases/${caseId}/escalations/${escalationId}/resolve`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getEvaluation(): Promise<EvaluationResponse> {
  return request<EvaluationResponse>("/evaluation");
}

export function getAuditEvents(limit = 100): Promise<AuditEventFeedResponse> {
  return request<AuditEventFeedResponse>(`/audit-events?limit=${limit}`);
}
