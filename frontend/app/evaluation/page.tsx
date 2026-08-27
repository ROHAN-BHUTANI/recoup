"use client";

import { getEvaluation } from "@/lib/api/client";
import { useApiData } from "@/hooks/useApiData";
import { LoadingState, ErrorState } from "@/components/status/States";
import { formatCurrency, formatPercent } from "@/lib/formatters";

export default function EvaluationPage() {
  const { data, error, loading, reload } = useApiData(getEvaluation);

  return (
    <div className="max-w-7xl mx-auto space-y-stack-lg">
      <div className="space-y-2">
        <h2 className="font-display-lg text-display-lg text-on-surface">Evaluation</h2>
        <p className="font-body-lg text-body-lg text-on-surface-variant">
          Does intelligent recovery outperform simple rules?
        </p>
      </div>

      {loading && <LoadingState label="Loading evaluation…" />}
      {error && <ErrorState message={error} onRetry={reload} />}

      {data && !data.available && (
        <div className="glass-card p-card-padding flex flex-col items-center text-center gap-3 py-16">
          <span className="material-symbols-outlined text-on-surface-variant text-[32px]" aria-hidden="true">
            science
          </span>
          <p className="font-headline-md text-headline-md text-on-surface">Evaluation not available yet</p>
          <p className="font-body-sm text-body-sm text-on-surface-variant max-w-lg">
            {data.reason}
          </p>
          {/* No Stitch mock percentages (63.6%, ₹8.17L, etc.) appear here or
              anywhere in this build -- this state is shown instead, exactly
              as required. */}
        </div>
      )}

      {data && data.available && data.strategies && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-gutter">
            <div className="glass-card p-card-padding">
              <p className="font-label-caps text-label-caps text-on-surface-variant uppercase mb-2">Batch ID</p>
              <p className="font-data-md text-data-md text-on-surface text-lg">{data.batch_id}</p>
            </div>
            <div className="glass-card p-card-padding">
              <p className="font-label-caps text-label-caps text-on-surface-variant uppercase mb-2">Seed</p>
              <p className="font-data-lg text-data-lg text-primary-fixed">{data.seed}</p>
            </div>
            <div className="glass-card p-card-padding">
              <p className="font-label-caps text-label-caps text-on-surface-variant uppercase mb-2">Cases Analyzed</p>
              <p className="metric-value text-on-surface">{data.case_count}</p>
            </div>
            <div className="glass-card p-card-padding">
              <p className="font-label-caps text-label-caps text-on-surface-variant uppercase mb-2">
                Total Revenue at Risk
              </p>
              <p className="metric-value text-on-surface">
                {data.revenue_at_risk !== null ? formatCurrency(data.revenue_at_risk) : "—"}
              </p>
            </div>
          </div>

          <div className="glass-card overflow-hidden">
            <div className="p-card-padding border-b border-surface-variant bg-surface-container/50">
              <h3 className="font-headline-md text-headline-md text-on-surface">Strategy Performance</h3>
            </div>
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-surface-variant">
                  <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant/60 uppercase">Strategy</th>
                  <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant/60 uppercase text-right">
                    Recovery Rate
                  </th>
                  <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant/60 uppercase text-right">
                    Total Recovered
                  </th>
                  <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant/60 uppercase text-right">
                    Unnecessary Actions
                  </th>
                </tr>
              </thead>
              <tbody className="font-data-md text-data-md">
                {data.strategies.map((s) => {
                  const isRecoup = s.strategy === "recoup_hybrid";
                  return (
                    <tr key={s.strategy} className={`border-b border-surface-variant last:border-b-0 ${isRecoup ? "bg-primary-fixed/5" : ""}`}>
                      <td className={`py-5 px-6 ${isRecoup ? "text-primary-fixed font-bold" : "text-on-surface font-body-md"}`}>
                        {s.strategy}
                      </td>
                      <td className={`py-5 px-6 text-right ${isRecoup ? "text-primary-fixed font-bold" : "text-on-surface-variant"}`}>
                        {formatPercent(s.recovery_rate)}
                      </td>
                      <td className="py-5 px-6 text-right text-on-surface">{formatCurrency(s.revenue_recovered)}</td>
                      <td className="py-5 px-6 text-right text-error">{formatPercent(s.unnecessary_intervention_rate)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
