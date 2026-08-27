"use client";

import { getCase } from "@/lib/api/client";
import { useApiData } from "@/hooks/useApiData";
import { CaseTimeline } from "@/components/timeline/CaseTimeline";
import { StatusBadge } from "@/components/status/StatusBadge";
import { LoadingState, ErrorState } from "@/components/status/States";
import { formatCaseId, formatCurrency, formatAction, formatDiagnosisCategory } from "@/lib/formatters";

export default function CaseDetailPage({ params }: { params: { id: string } }) {
  const caseId = Number(params.id);
  const { data, error, loading, reload } = useApiData(() => getCase(caseId), [caseId]);

  if (loading) return <LoadingState label="Loading case…" />;
  if (error) return <ErrorState message={error} onRetry={reload} />;
  if (!data) return null;

  return (
    <div className="max-w-7xl mx-auto space-y-stack-lg">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-stack-md border-b border-outline-variant pb-stack-lg">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <span className="font-data-md text-data-md text-on-surface-variant">{formatCaseId(data.case_id)}</span>
            <StatusBadge state={data.state} />
          </div>
          <h2 className="font-display-lg text-display-lg text-on-surface">{formatCurrency(data.amount)}</h2>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-gutter">
        <div className="lg:col-span-8 space-y-stack-lg">
          <div className="bg-surface-container-low rounded-xl border border-outline-variant p-card-padding">
            <h3 className="font-label-caps text-label-caps text-on-surface-variant mb-stack-lg uppercase tracking-widest">
              Recovery Journey
            </h3>
            {/* Renders DETECT -> DIAGNOSE -> PROPOSE -> POLICY -> EXECUTE ->
                OUTCOME as the real, backend-recorded audit trail -- the
                frontend renders backend state, it does not calculate it. */}
            <CaseTimeline events={data.timeline} />
          </div>

          {data.latest_diagnosis && data.latest_intervention && (
            <div className="glass-panel rounded-xl border border-outline-variant p-card-padding relative overflow-hidden">
              <div className="flex items-center gap-2 mb-stack-md">
                <span className="material-symbols-outlined text-primary-fixed" aria-hidden="true">psychology</span>
                <h3 className="font-label-caps text-label-caps text-primary-fixed uppercase tracking-widest">
                  AI Decision Summary
                </h3>
              </div>
              <p className="font-body-lg text-body-lg text-on-surface leading-relaxed">
                &ldquo;{data.latest_diagnosis.rationale_summary} {data.latest_intervention.rationale_summary}&rdquo;
              </p>
            </div>
          )}
        </div>

        <div className="lg:col-span-4">
          <div className="bg-surface-container-low rounded-xl border border-outline-variant p-card-padding sticky top-[88px]">
            <h3 className="font-label-caps text-label-caps text-on-surface-variant mb-stack-lg uppercase tracking-widest border-b border-[#2C2C2E] pb-2">
              Case Summary
            </h3>
            <dl className="space-y-stack-md">
              <Row label="Recovery Amount" value={formatCurrency(data.amount)} accent />
              <Row
                label="Root Cause"
                value={data.latest_diagnosis ? formatDiagnosisCategory(data.latest_diagnosis.category) : "Not yet diagnosed"}
              />
              <Row
                label="AI Confidence"
                value={data.latest_diagnosis ? `${Math.round(data.latest_diagnosis.confidence * 100)}%` : "—"}
              />
              <Row label="Action" value={data.latest_intervention ? formatAction(data.latest_intervention.action) : "—"} />
              <Row
                label="Policy Status"
                value={
                  data.latest_policy_decision
                    ? data.latest_policy_decision.approved
                      ? "APPROVED"
                      : `REJECTED (${data.latest_policy_decision.reason})`
                    : "—"
                }
              />
              <Row
                label="Outcome"
                value={
                  data.latest_outcome
                    ? data.latest_outcome.recovered
                      ? "RECOVERED"
                      : "NOT RECOVERED"
                    : "Pending"
                }
              />
            </dl>
          </div>
        </div>
      </div>
    </div>
  );
}

function Row({ label, value, accent = false }: { label: string; value: string; accent?: boolean }) {
  return (
    <div className="flex justify-between items-center border-t border-[#2C2C2E] first:border-t-0 first:pt-0 pt-stack-md">
      <dt className="font-body-sm text-body-sm text-on-surface-variant">{label}</dt>
      <dd className={`font-data-md text-data-md ${accent ? "text-primary-fixed" : "text-on-surface"}`}>{value}</dd>
    </div>
  );
}
