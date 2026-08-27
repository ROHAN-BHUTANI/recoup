"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/", label: "Overview", icon: "dashboard" },
  { href: "/risk", label: "Revenue at Risk", icon: "monetization_on" },
  { href: "/escalations", label: "Escalation Queue", icon: "priority_high" },
  { href: "/evaluation", label: "Batch Evaluation", icon: "insights" },
  { href: "/audit", label: "Audit Trail", icon: "history_edu" },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden md:flex bg-surface h-screen w-72 border-r border-outline-variant flex-col py-container-margin px-stack-md sticky top-0 z-40">
      <div className="mb-stack-lg flex items-center gap-stack-sm px-stack-md">
        <span
          className="material-symbols-outlined text-primary-fixed text-[32px]"
          style={{ fontVariationSettings: "'FILL' 1" }}
          aria-hidden="true"
        >
          assured_workload
        </span>
        <div>
          <h1 className="font-headline-lg text-headline-lg font-bold text-primary-fixed tracking-tight leading-none">
            RECOUP
          </h1>
          <p className="font-label-caps text-label-caps text-on-surface-variant mt-1 uppercase">
            Precision Recovery
          </p>
        </div>
      </div>
      <nav className="flex-1 flex flex-col gap-2" aria-label="Primary">
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              aria-current={active ? "page" : undefined}
              className={
                active
                  ? "flex items-center gap-3 px-stack-md py-3 rounded-lg text-primary-fixed font-bold border-r-2 border-primary-fixed bg-surface-container-high transition-colors duration-200"
                  : "flex items-center gap-3 px-stack-md py-3 rounded-lg text-on-surface-variant font-medium hover:bg-surface-container-high transition-colors duration-200"
              }
            >
              <span className="material-symbols-outlined" aria-hidden="true">
                {item.icon}
              </span>
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
