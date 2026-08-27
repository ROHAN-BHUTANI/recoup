"use client";

import Link from "next/link";
import { getAuditEvents } from "@/lib/api/client";
import { useApiData } from "@/hooks/useApiData";
import { LoadingState, ErrorState, EmptyState } from "@/components/status/States";
import { formatCaseId, formatEventType, formatTimestamp } from "@/lib/formatters";

/**
 * Designed fresh (no Stitch source) -- purpose per your brief: "nothing
 * important happened invisibly." Every row is a real audit_events row from
 * the backend; only concise payload_summary text is shown, never raw model
 * output, per Constitution §11 and your explicit instruction here.
 */
export default function AuditTrailPage() {
  const { data, error, loading, reload } = useApiData(() => getAuditEvents(100));

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-stack-lg">
        <h2 className="font-headline-lg text-headline-lg font-semibold text-on-surface mb-2">Audit Trail</h2>
        <p className="font-body-lg text-body-lg text-on-surface-variant">
          Every detection, diagnosis, policy decision, and outcome, in order.
        </p>
      </div>

      {loading && <LoadingState label="Loading audit trail…" />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && data.events.length === 0 && (
        <EmptyState
          title="No audit events yet"
          hint="Events appear here the moment any case is processed. See scripts/seed_dev_cases.py for development data."
        />
      )}
      {data && data.events.length > 0 && (
        <div className="glass-panel rounded-xl overflow-hidden shadow-2xl">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-outline-variant bg-surface-container/50">
                <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70">
                  Timestamp
                </th>
                <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70">
                  Event
                </th>
                <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70">
                  Case
                </th>
                <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70">
                  Summary
                </th>
              </tr>
            </thead>
            <tbody className="font-body-sm text-body-sm divide-y divide-outline-variant">
              {data.events.map((e, i) => (
                <tr key={i} className="hover:bg-surface-container-high transition-colors">
                  <td className="py-3 px-6 font-data-md text-data-md text-on-surface-variant whitespace-nowrap">
                    {formatTimestamp(e.timestamp)}
                  </td>
                  <td className="py-3 px-6 text-on-surface font-medium whitespace-nowrap">
                    {formatEventType(e.event_type)}
                  </td>
                  <td className="py-3 px-6">
                    <Link href={`/cases/${e.case_id}`} className="font-data-md text-data-md text-primary-fixed hover:underline">
                      {formatCaseId(e.case_id)}
                    </Link>
                  </td>
                  <td className="py-3 px-6 text-on-surface-variant">{e.payload_summary}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
