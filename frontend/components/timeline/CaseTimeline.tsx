import { formatEventType, formatTimestamp } from "@/lib/formatters";
import type { AuditEventOut } from "@/lib/types/api";

export function CaseTimeline({ events }: { events: AuditEventOut[] }) {
  if (events.length === 0) {
    return <p className="font-body-sm text-body-sm text-on-surface-variant">No audit events recorded yet.</p>;
  }

  return (
    <ol className="relative pl-4 space-y-6">
      <div className="absolute left-[19px] top-2 bottom-2 w-[2px] bg-[#2C2C2E]" aria-hidden="true" />
      {events.map((e, i) => {
        const isLast = i === events.length - 1;
        return (
          <li key={i} className="relative flex gap-stack-md items-start">
            <div
              className={
                isLast
                  ? "absolute left-[-24px] top-0.5 w-[18px] h-[18px] rounded-full bg-primary-fixed/20 blur-[4px] z-0"
                  : ""
              }
              aria-hidden="true"
            />
            <div
              className={
                isLast
                  ? "absolute left-[-20px] top-1.5 w-[10px] h-[10px] rounded-full bg-primary-fixed z-10"
                  : "absolute left-[-21px] top-1.5 w-3 h-3 rounded-full border-2 border-[#2C2C2E] bg-surface-container-low z-10"
              }
              aria-hidden="true"
            />
            <div className="flex-1">
              <div className="flex justify-between items-center mb-1">
                <h4 className={`font-body-md text-body-md font-semibold ${isLast ? "text-primary-fixed" : "text-on-surface"}`}>
                  {formatEventType(e.event_type)}
                </h4>
                <span className={`font-data-md text-data-md ${isLast ? "text-primary-fixed" : "text-on-surface-variant"}`}>
                  {formatTimestamp(e.timestamp)}
                </span>
              </div>
              {/* Concise operational summary only -- never raw model
                  chain-of-thought (Constitution §11). This is exactly the
                  string the backend already stores in payload_summary. */}
              <p className="font-body-sm text-body-sm text-on-surface-variant">{e.payload_summary}</p>
            </div>
          </li>
        );
      })}
    </ol>
  );
}
