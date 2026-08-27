/**
 * The Stitch source's TopBar included a search input ("Search case ID,
 * instrument...") with no backend endpoint behind it. Per the "no
 * decorative buttons pretending to work" rule, it's omitted here rather
 * than shipped as a fake control -- case lookup is available via the
 * Revenue at Risk table's real data instead. Re-add once/if a real search
 * endpoint exists.
 */
export function TopBar() {
  return (
    <header className="glass-header flex justify-between items-center w-full px-gutter h-16 sticky top-0 z-30">
      <div className="flex items-center gap-4 md:hidden">
        <span
          className="material-symbols-outlined text-primary-fixed text-[28px]"
          style={{ fontVariationSettings: "'FILL' 1" }}
          aria-hidden="true"
        >
          assured_workload
        </span>
        <span className="font-headline-md text-headline-md font-semibold text-on-surface tracking-tight">
          RECOUP
        </span>
      </div>
      <div className="hidden md:block" />
      <div className="flex items-center gap-3 px-3 py-1.5 rounded-full bg-primary-fixed/10 border border-primary-fixed/20">
        <div className="w-2 h-2 rounded-full bg-primary-fixed animate-pulse" aria-hidden="true" />
        <span className="font-label-caps text-label-caps text-primary-fixed">Recovery Engine Active</span>
      </div>
    </header>
  );
}
