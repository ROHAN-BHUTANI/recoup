"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/", label: "Overview", icon: "dashboard" },
  { href: "/risk", label: "At Risk", icon: "monetization_on" },
  { href: "/escalations", label: "Escalate", icon: "priority_high" },
  { href: "/evaluation", label: "Eval", icon: "insights" },
  { href: "/audit", label: "Audit", icon: "history_edu" },
];

export function MobileNav() {
  const pathname = usePathname();

  return (
    <nav
      aria-label="Primary (mobile)"
      className="md:hidden fixed bottom-0 left-0 right-0 z-40 bg-surface border-t border-outline-variant flex justify-around py-2"
    >
      {NAV_ITEMS.map((item) => {
        const active = pathname === item.href;
        return (
          <Link
            key={item.href}
            href={item.href}
            aria-current={active ? "page" : undefined}
            className={`flex flex-col items-center gap-0.5 px-2 py-1 rounded-lg text-[11px] font-label-caps ${
              active ? "text-primary-fixed" : "text-on-surface-variant"
            }`}
          >
            <span className="material-symbols-outlined text-[22px]" aria-hidden="true">
              {item.icon}
            </span>
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}
