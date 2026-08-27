"use client";

import { useState } from "react";
import Link from "next/link";
import { getEscalations, resolveEscalation } from "@/lib/api/client";
import { useApiData } from "@/hooks/useApiData";
import { LoadingState, ErrorState, EmptyState } from "@/components/status/States";
import { StatusBadge } from "@/components/status/StatusBadge";
import { formatCaseId, formatCurrency } from "@/lib/formatters";
import { ApiError } from "@/lib/api/client";
import type { EscalationOut } from "@/lib/types/api";

/**
 * Designed fresh -- no Stitch source exists for this screen (it was only a
 * sidebar link with no page behind it). Same design system: graphite
 * surfaces, lime accent, glass panels, restrained borders.
 *
 * "PENDING REVIEW / IN REVIEW / RESOLVED / BLOCKED" from your brief are
 * collapsed to what the backend actually models: an escalation is either
 * unresolved (its case sits in ESCALATED) or resolved (RECOVERED /
 * WRITTEN_OFF). No new domain states are invented for the UI.
 */
export default function EscalationsPage() {
  const [showResolved, setShowResolved] = useState(false);
  const { data, error, loading, reload } = useApiData(
    () => getEscalations({ resolved: showResolved }),
    [showResolved]
  );

  return (
    <div className="max-w-[1400px] mx-auto">
      <div className="mb-stack-lg">
        <h2 className="font-headline-lg text-headline-lg font-semibold text-on-surface mb-2">Escalation Queue</h2>
        <p className="font-body-lg text-body-lg text-on-surface-variant">
          What requires human judgment right now.
        </p>
      </div>

      <div className="mb-stack-lg border-b border-outline-variant flex gap-1">
        {[
          { label: "Pending", value: false },
          { label: "Resolved", value: true },
        ].map((t) => (
          <button
            key={t.label}
            onClick={() => setShowResolved(t.value)}
            className={`px-4 py-3 font-label-caps text-label-caps uppercase tracking-wider rounded-t-md transition-colors ${
              showResolved === t.value
                ? "text-primary-fixed border-b-2 border-primary-fixed bg-primary-fixed/5"
                : "text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {loading && <LoadingState label="Loading escalations…" />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && data.escalations.length === 0 && (
        <EmptyState
          title={showResolved ? "No resolved escalations yet" : "Nothing pending review"}
          hint={
            showResolved
              ? undefined
              : "Cases only appear here when the policy engine routes them to a human -- amount above threshold, retry limit reached with no other option, or ambiguous/malformed diagnosis."
          }
        />
      )}
      {data && data.escalations.length > 0 && (
        <EscalationTable escalations={data.escalations} resolvable={!showResolved} onResolved={reload} />
      )}
    </div>
  );
}

function EscalationTable({
  escalations,
  resolvable,
  onResolved,
}: {
  escalations: EscalationOut[];
  resolvable: boolean;
  onResolved: () => void;
}) {
  const [resolvingId, setResolvingId] = useState<number | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  async function handleResolve(esc: EscalationOut, resolution: "recovered" | "written_off") {
    setResolvingId(esc.escalation_id);
    setActionError(null);
    try {
      await resolveEscalation(esc.case_id, esc.escalation_id, {
        resolved_by: "ops_console",
        resolution,
      });
      onResolved();
    } catch (err) {
      setActionError(err instanceof ApiError ? err.detail : "Could not resolve this escalation.");
    } finally {
      setResolvingId(null);
    }
  }

  return (
    <div className="glass-panel rounded-xl overflow-hidden shadow-2xl">
      {actionError && (
        <div role="alert" className="px-6 py-3 bg-error/10 text-error font-body-sm text-body-sm border-b border-error/20">
          {actionError}
        </div>
      )}
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-outline-variant bg-surface-container/50">
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70">Case</th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 text-right">
                Amount
              </th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70">Reason</th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70">State</th>
              {resolvable && (
                <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 text-right">
                  Action
                </th>
              )}
            </tr>
          </thead>
          <tbody className="font-body-sm text-body-sm divide-y divide-outline-variant">
            {escalations.map((esc) => (
              <tr key={esc.escalation_id} className="hover:bg-surface-container-high transition-colors">
                <td className="py-3 px-6">
                  <Link href={`/cases/${esc.case_id}`} className="font-data-md text-data-md text-on-surface hover:text-primary-fixed">
                    {formatCaseId(esc.case_id)}
                  </Link>
                </td>
                <td className="py-3 px-6 text-right font-data-md text-data-md text-on-surface">
                  {formatCurrency(esc.amount)}
                </td>
                <td className="py-3 px-6 text-on-surface-variant">{esc.reason}</td>
                <td className="py-3 px-6">{esc.case_state && <StatusBadge state={esc.case_state} />}</td>
                {resolvable && (
                  <td className="py-3 px-6 text-right">
                    <div className="flex gap-2 justify-end">
                      <button
                        disabled={resolvingId === esc.escalation_id}
                        onClick={() => handleResolve(esc, "recovered")}
                        className="px-3 py-1.5 rounded border border-primary-fixed/30 text-primary-fixed font-label-caps text-[11px] uppercase hover:bg-primary-fixed/10 transition-colors disabled:opacity-50"
                      >
                        Mark Recovered
                      </button>
                      <button
                        disabled={resolvingId === esc.escalation_id}
                        onClick={() => handleResolve(esc, "written_off")}
                        className="px-3 py-1.5 rounded border border-outline-variant text-on-surface-variant font-label-caps text-[11px] uppercase hover:bg-surface-container-high transition-colors disabled:opacity-50"
                      >
                        Write Off
                      </button>
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
