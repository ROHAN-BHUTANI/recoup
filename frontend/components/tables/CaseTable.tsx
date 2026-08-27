"use client";

import { useRouter } from "next/navigation";
import { StatusBadge } from "@/components/status/StatusBadge";
import {
  formatCaseId,
  formatCurrency,
  formatDiagnosisCategory,
  formatAction,
} from "@/lib/formatters";
import type { CaseSummary } from "@/lib/types/api";

/**
 * Column set intentionally excludes "Policy Strategy" (Conservative Yield /
 * Aggressive Recovery / etc.) -- per your Decision 1, that Stitch-invented
 * concept has no backend representation and is dropped, not faked.
 */
export function CaseTable({ cases }: { cases: CaseSummary[] }) {
  const router = useRouter();

  return (
    <div className="glass-panel rounded-xl overflow-hidden shadow-2xl">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-outline-variant bg-surface-container/50">
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 whitespace-nowrap">
                Case
              </th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 whitespace-nowrap text-right">
                Amount
              </th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 whitespace-nowrap">
                Diagnosis
              </th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 whitespace-nowrap">
                Confidence
              </th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 whitespace-nowrap">
                Recommended Intervention
              </th>
              <th className="py-4 px-6 font-label-caps text-label-caps text-on-surface-variant uppercase opacity-70 whitespace-nowrap text-right">
                Current State
              </th>
            </tr>
          </thead>
          <tbody className="font-body-sm text-body-sm divide-y divide-outline-variant">
            {cases.map((c) => (
              <tr
                key={c.case_id}
                onClick={() => router.push(`/cases/${c.case_id}`)}
                className="hover:bg-surface-container-high transition-colors group cursor-pointer h-[64px]"
              >
                <td className="py-3 px-6">
                  <div className="flex items-center gap-2">
                    <span className="font-data-md text-data-md text-on-surface">{formatCaseId(c.case_id)}</span>
                    <span
                      className="material-symbols-outlined text-[16px] text-on-surface-variant opacity-0 group-hover:opacity-100 transition-opacity"
                      aria-hidden="true"
                    >
                      open_in_new
                    </span>
                  </div>
                </td>
                <td className="py-3 px-6 text-right font-data-md text-data-md text-on-surface">
                  {formatCurrency(c.amount)}
                </td>
                <td className="py-3 px-6 text-on-surface-variant truncate max-w-[220px]">
                  {c.diagnosis_category ? formatDiagnosisCategory(c.diagnosis_category) : "—"}
                </td>
                <td className="py-3 px-6">
                  {c.confidence !== null ? (
                    <div className="flex items-center gap-2">
                      <div className="w-16 h-1.5 bg-surface-container-highest rounded-full overflow-hidden">
                        <div
                          className="h-full bg-primary-fixed"
                          style={{ width: `${Math.round(c.confidence * 100)}%` }}
                        />
                      </div>
                      <span className="font-data-md text-data-md text-primary-fixed">
                        {Math.round(c.confidence * 100)}%
                      </span>
                    </div>
                  ) : (
                    "—"
                  )}
                </td>
                <td className="py-3 px-6 text-on-surface">
                  {c.recommended_action ? formatAction(c.recommended_action) : "—"}
                </td>
                <td className="py-3 px-6 text-right">
                  <StatusBadge state={c.state} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
