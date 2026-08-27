"use client";

import { useState } from "react";
import { getCases } from "@/lib/api/client";
import { useApiData } from "@/hooks/useApiData";
import { CaseTable } from "@/components/tables/CaseTable";
import { LoadingState, ErrorState, EmptyState } from "@/components/status/States";
import type { RecoveryState } from "@/lib/types/api";

const STATE_FILTERS: { label: string; value: RecoveryState | undefined }[] = [
  { label: "All Cases", value: undefined },
  { label: "Diagnosing", value: "DIAGNOSING" },
  { label: "Escalated", value: "ESCALATED" },
  { label: "Recovered", value: "RECOVERED" },
  { label: "Stopped", value: "STOPPED" },
];

export default function RiskPage() {
  const [stateFilter, setStateFilter] = useState<RecoveryState | undefined>(undefined);
  const { data, error, loading, reload } = useApiData(
    () => getCases(stateFilter ? { state: stateFilter } : undefined),
    [stateFilter]
  );

  return (
    <div className="max-w-[1400px] mx-auto">
      <div className="flex justify-between items-end mb-stack-lg">
        <div>
          <h2 className="font-headline-lg text-headline-lg font-semibold text-on-surface mb-2">Revenue at Risk</h2>
          <p className="font-body-lg text-body-lg text-on-surface-variant">
            Every recoverable payment, ranked by expected recovery opportunity.
          </p>
        </div>
      </div>

      {/* Filter tabs are real client-side filters against the state enum the
          backend actually supports -- the Stitch source's "Transient /
          Instrument / Soft Decline / Terminal" tabs mixed diagnosis-category
          and case-state concepts inconsistently; these map 1:1 to
          RecoveryState instead of inventing a new grouping. */}
      <div className="mb-stack-lg border-b border-outline-variant flex gap-1 overflow-x-auto">
        {STATE_FILTERS.map((f) => (
          <button
            key={f.label}
            onClick={() => setStateFilter(f.value)}
            className={`px-4 py-3 font-label-caps text-label-caps uppercase tracking-wider whitespace-nowrap rounded-t-md transition-colors ${
              stateFilter === f.value
                ? "text-primary-fixed border-b-2 border-primary-fixed bg-primary-fixed/5"
                : "text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {loading && <LoadingState label="Loading cases…" />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && data.cases.length === 0 && (
        <EmptyState
          title="No at-risk cases found"
          hint="Either no cases match this filter, or no batch has been run yet. See scripts/seed_dev_cases.py for development data."
        />
      )}
      {data && data.cases.length > 0 && (
        <>
          <CaseTable cases={data.cases} />
          <p className="font-body-sm text-body-sm text-on-surface-variant mt-4">
            Showing {data.cases.length} of {data.total} at-risk payments
          </p>
        </>
      )}
    </div>
  );
}
