export function LoadingState({ label = "Loading…" }: { label?: string }) {
  return (
    <div role="status" aria-live="polite" className="flex items-center justify-center py-16 gap-3 text-on-surface-variant">
      <span className="w-4 h-4 rounded-full border-2 border-outline-variant border-t-primary-fixed animate-spin" />
      <span className="font-body-sm text-body-sm">{label}</span>
    </div>
  );
}

export function EmptyState({
  title,
  hint,
}: {
  title: string;
  hint?: string;
}) {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-2 text-center px-6">
      <span className="material-symbols-outlined text-on-surface-variant text-[32px]" aria-hidden="true">
        inbox
      </span>
      <p className="font-body-md text-body-md text-on-surface">{title}</p>
      {hint && <p className="font-body-sm text-body-sm text-on-surface-variant max-w-md">{hint}</p>}
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="flex flex-col items-center justify-center py-16 gap-3 text-center px-6">
      <span className="material-symbols-outlined text-error text-[32px]" aria-hidden="true">
        error
      </span>
      <p className="font-body-md text-body-md text-error">{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-4 py-2 rounded-lg border border-outline-variant text-on-surface font-label-caps text-label-caps hover:bg-surface-container-high transition-colors"
        >
          Retry
        </button>
      )}
    </div>
  );
}
