import { formatState } from "@/lib/formatters";
import type { RecoveryState } from "@/lib/types/api";

const STATE_STYLES: Record<RecoveryState, { bg: string; text: string; border: string; icon: string }> = {
  NEW: { bg: "bg-surface-container-highest", text: "text-on-surface-variant", border: "border-outline-variant", icon: "fiber_new" },
  RISK_DETECTED: { bg: "bg-error/10", text: "text-error", border: "border-error/20", icon: "warning" },
  DIAGNOSING: { bg: "bg-secondary-container/10", text: "text-secondary-container", border: "border-secondary-container/20", icon: "search" },
  INTERVENTION_PROPOSED: { bg: "bg-tertiary-container/10", text: "text-tertiary-container", border: "border-tertiary-container/20", icon: "psychology" },
  POLICY_CHECK: { bg: "bg-tertiary-container/10", text: "text-tertiary-container", border: "border-tertiary-container/20", icon: "gavel" },
  EXECUTING: { bg: "bg-primary-fixed/10", text: "text-primary-fixed", border: "border-primary-fixed/20", icon: "autorenew" },
  OUTCOME_RECEIVED: { bg: "bg-surface-container-highest", text: "text-on-surface-variant", border: "border-outline-variant", icon: "hourglass_bottom" },
  RECOVERED: { bg: "bg-primary-fixed/10", text: "text-primary-fixed", border: "border-primary-fixed/20", icon: "check_circle" },
  STOPPED: { bg: "bg-surface-container-highest", text: "text-on-surface-variant", border: "border-outline-variant", icon: "pause" },
  ESCALATED: { bg: "bg-secondary-container/10", text: "text-secondary-container", border: "border-secondary-container/20", icon: "priority_high" },
  WRITTEN_OFF: { bg: "bg-error/10", text: "text-error", border: "border-error/20", icon: "block" },
};

export function StatusBadge({ state }: { state: RecoveryState }) {
  const style = STATE_STYLES[state];
  return (
    <span
      className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full border font-label-caps text-[11px] uppercase ${style.bg} ${style.text} ${style.border}`}
    >
      <span className="material-symbols-outlined text-[12px]" aria-hidden="true">
        {style.icon}
      </span>
      {/* Text label always present -- state is never communicated by color alone. */}
      <span>{formatState(state)}</span>
    </span>
  );
}
