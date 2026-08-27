export function MetricCard({
  label,
  value,
  icon,
  accent = false,
  subtext,
}: {
  label: string;
  value: string;
  icon: string;
  accent?: boolean;
  subtext?: string;
}) {
  return (
    <div
      className={`glass-panel rounded-xl p-card-padding flex flex-col justify-between relative overflow-hidden ${
        accent ? "border-primary-fixed/30 shadow-[0_0_20px_rgba(195,244,0,0.05)]" : ""
      }`}
    >
      {accent && (
        <div
          className="absolute top-0 right-0 w-32 h-32 bg-primary-fixed/5 rounded-full blur-3xl -mr-10 -mt-10 pointer-events-none"
          aria-hidden="true"
        />
      )}
      <div className="flex justify-between items-start mb-4 relative z-10">
        <h3
          className={`font-label-caps text-label-caps uppercase tracking-wider ${
            accent ? "text-primary-fixed" : "text-on-surface-variant"
          }`}
        >
          {label}
        </h3>
        <span
          className={`material-symbols-outlined ${accent ? "text-primary-fixed" : "text-outline"}`}
          aria-hidden="true"
        >
          {icon}
        </span>
      </div>
      <div
        className={`font-display-lg text-display-lg font-data-md relative z-10 ${
          accent ? "text-primary-fixed neon-glow" : "text-on-surface"
        }`}
      >
        {value}
      </div>
      {subtext && (
        <div className="mt-4 font-body-sm text-body-sm text-on-surface-variant relative z-10">{subtext}</div>
      )}
    </div>
  );
}
