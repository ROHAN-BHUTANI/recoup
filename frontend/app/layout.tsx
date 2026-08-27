import type { Metadata } from "next";
import type { ReactNode } from "react";
import { AppShell } from "@/components/layout/AppShell";
import "./globals.css";

/**
 * Uses plain <link> tags rather than next/font/google. next/font is the
 * better production pattern (self-hosted at build time, no runtime
 * request, no layout shift) and was tried here first -- but it requires
 * network access to fonts.googleapis.com AT BUILD TIME, which this
 * sandbox's egress allowlist does not include (verified: the build fails
 * here with "Failed to fetch `Inter` from Google Fonts"). On a normal
 * machine with standard internet access, switching to next/font/google
 * for Inter and JetBrains Mono would work and is recommended -- Geist and
 * Material Symbols aren't next/font-compatible either way. Documented here
 * rather than shipping an untested claim.
 */
export const metadata: Metadata = {
  title: "Recoup — Revenue Recovery",
  description: "Bounded AI revenue recovery agent for payment failures.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className="dark">
      <head>
        <link
          href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap"
          rel="stylesheet"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Geist:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="font-body-md text-body-md antialiased overflow-x-hidden">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
