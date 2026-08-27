"use client";

import Link from "next/link";
import { RecoveryEngine3D } from "@/components/recovery-flow/RecoveryEngine3D";
import { getDashboardSummary } from "@/lib/api/client";
import { useApiData } from "@/hooks/useApiData";
import { MetricCard } from "@/components/metrics/MetricCard";
import { RecoveryFlow } from "@/components/recovery-flow/RecoveryFlow";
import { LoadingState, ErrorState, EmptyState } from "@/components/status/States";
import { StatusBadge } from "@/components/status/StatusBadge";
import {
  formatCaseId,
  formatCurrency,
  formatPercent,
  formatDiagnosisCategory,
  formatAction,
} from "@/lib/formatters";

export default function OverviewPage() {
  const { data, error, loading, reload } = useApiData(getDashboardSummary);

  return (
    <div>
      <div className="mb-stack-lg relative">
        {/* Decorative only -- isolated component, no props/state cross into
            application logic. See RecoveryEngine3D.tsx for cleanup/
            reduced-motion/WebGL-fallback handling. */}
        <RecoveryEngine3D />
        <div className="relative z-10">
          <h2 className="font-display-lg text-display-lg text-on-surface mb-2 tracking-tight">Revenue Recovery</h2>
          <p className="font-body-lg text-body-lg text-on-surface-variant max-w-2xl">
            Turn payment failures into measurable recovery.
          </p>
        </div>
      </div>

      {loading && <LoadingState label="Loading dashboard…" />}
      {error && <ErrorState message={error} onRetry={reload} />}

      {data && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-gutter mb-stack-lg">
            <MetricCard label="Revenue at Risk" value={formatCurrency(data.revenue_at_risk)} icon="warning" />
            <MetricCard
              label="Revenue Recovered"
              value={formatCurrency(data.revenue_recovered)}
              icon="verified"
              accent
            />
            <MetricCard label="Recovery Rate" value={formatPercent(data.recovery_rate)} icon="analytics" />
            <MetricCard
              label="Cases Recovered"
              value={String(data.cases_recovered)}
              icon="fact_check"
              subtext={`Out of ${data.cases_flagged} flagged`}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-gutter mb-stack-lg">
            <div className="glass-panel rounded-xl p-card-padding flex flex-col">
              <h3 className="font-headline-md text-headline-md text-on-surface mb-2">Recovery Performance</h3>
              <p className="font-body-sm text-body-sm text-on-surface-variant">
                Strategy comparison lives on the{" "}
                <Link href="/evaluation" className="text-primary-fixed hover:underline">
                  Batch Evaluation
                </Link>{" "}
                screen once evaluation data exists — not duplicated here as a second chart.
              </p>
            </div>
            <RecoveryFlow flow={data.flow} />
          </div>

          <div className="glass-panel rounded-xl flex flex-col overflow-hidden">
            <div className="p-card-padding border-b border-[#2C2C2E] flex justify-between items-center">
              <div>
                <h3 className="font-headline-md text-headline-md text-on-surface">High-Value Opportunities</h3>
                <p className="font-body-sm text-body-sm text-on-surface-variant mt-1">
                  Actionable insights requiring immediate intervention.
                </p>
              </div>
              <Link
                href="/risk"
                className="text-primary-fixed font-label-caps text-label-caps uppercase hover:text-primary-fixed-dim border border-primary-fixed/30 px-4 py-2 rounded flex items-center gap-2 transition-colors"
              >
                View All <span className="material-symbols-outlined text-sm" aria-hidden="true">arrow_forward</span>
              </Link>
            </div>
            {data.top_opportunities.length === 0 ? (
              <EmptyState
                title="No cases yet"
                hint="No recovery cases exist in the database yet. Run scripts/seed_dev_cases.py for development data, or generate a real batch once Milestone M1's synthetic generator is built."
              />
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse min-w-[900px]">
                  <thead>
                    <tr className="bg-surface-container-high/30 border-b border-[#2C2C2E]">
                      <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant opacity-60 uppercase">
                        Case
                      </th>
                      <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant opacity-60 uppercase">
                        Amount
                      </th>
                      <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant opacity-60 uppercase">
                        AI Diagnosis
                      </th>
                      <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant opacity-60 uppercase">
                        Recommended Action
                      </th>
                      <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant opacity-60 uppercase">
                        Status
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#2C2C2E]">
                    {data.top_opportunities.map((o) => (
                      <tr key={o.case_id} className="hover:bg-surface-container-high transition-colors">
                        <td className="py-3 px-6 font-data-md text-data-md text-on-surface">
                          <Link href={`/cases/${o.case_id}`} className="hover:text-primary-fixed">
                            {formatCaseId(o.case_id)}
                          </Link>
                        </td>
                        <td className="py-3 px-6 font-data-md text-data-md text-on-surface">
                          {formatCurrency(o.amount)}
                        </td>
                        <td className="py-3 px-6 text-on-surface-variant">
                          {o.diagnosis_category ? formatDiagnosisCategory(o.diagnosis_category) : "—"}
                        </td>
                        <td className="py-3 px-6 text-on-surface">
                          {o.recommended_action ? formatAction(o.recommended_action) : "—"}
                        </td>
                        <td className="py-3 px-6">
                          <StatusBadge state={o.state} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
