import type { RecoveryFlowStageCounts } from "@/lib/types/api";

/**
 * Stitch's version of this component (ui.razorpay.txt lines ~289-336) was
 * purely decorative -- five nodes with no data behind them. This version
 * renders the SAME visual structure but driven by real per-state case
 * counts from GET /dashboard/summary, collapsing the 11 backend states
 * into the 5 stages the visual metaphor uses.
 */
const STAGES: { label: string; icon: string; states: string[] }[] = [
  { label: "Payment Event", icon: "credit_card", states: ["NEW"] },
  { label: "Risk Detected", icon: "warning", states: ["RISK_DETECTED"] },
  {
    label: "Root Cause",
    icon: "search",
    states: ["DIAGNOSING", "INTERVENTION_PROPOSED", "POLICY_CHECK"],
  },
  { label: "Intervention", icon: "psychology", states: ["EXECUTING", "OUTCOME_RECEIVED"] },
  { label: "Recovery", icon: "check_circle", states: ["RECOVERED"] },
];

export function RecoveryFlow({ flow }: { flow: RecoveryFlowStageCounts }) {
  const stageCounts = STAGES.map((s) => s.states.reduce((sum, st) => sum + (flow.counts[st] ?? 0), 0));

  return (
    <div className="glass-panel rounded-xl p-card-padding flex flex-col">
      <h3 className="font-headline-md text-headline-md text-on-surface mb-6">Recovery Flow</h3>
      <div className="flex-1 relative flex items-center justify-center min-h-[220px]">
        <div className="absolute w-[80%] h-0.5 bg-[#2C2C2E] z-0 hidden sm:block" aria-hidden="true" />
        <div className="flex flex-col sm:flex-row justify-between items-center w-full h-full relative z-10 py-4 sm:py-0 gap-6 sm:gap-0">
          {STAGES.map((stage, i) => {
            const isRecovery = stage.label === "Recovery";
            return (
              <div key={stage.label} className="flex flex-col items-center gap-2 w-24">
                <div
                  className={
                    isRecovery
                      ? "w-12 h-12 rounded-full bg-[#1C1C1E] border-2 border-primary-fixed flex items-center justify-center relative node-glow z-20"
                      : "w-10 h-10 rounded-full bg-surface-container-highest border border-outline-variant flex items-center justify-center relative"
                  }
                >
                  <span
                    className={`material-symbols-outlined text-sm ${isRecovery ? "text-primary-fixed" : "text-on-surface"}`}
                    aria-hidden="true"
                  >
                    {stage.icon}
                  </span>
                </div>
                <span
                  className={`font-label-caps text-label-caps text-center leading-tight ${
                    isRecovery ? "text-primary-fixed" : "text-on-surface-variant"
                  }`}
                >
                  {stage.label}
                </span>
                <span className="font-data-md text-data-md text-on-surface">{stageCounts[i]}</span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
