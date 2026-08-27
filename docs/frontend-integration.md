# Frontend Integration

Companion to `docs/frontend-integration-audit.md` (the original Phase A–C audit record,
kept as-is, not overwritten). This document covers what was actually built (Phases D–P).

## Architecture

Next.js 14 (App Router) + TypeScript + Tailwind, consuming the FastAPI backend over a
typed REST client. No business logic (policy, eligibility, state transitions, retry
limits) exists in the frontend — it renders backend truth and invokes authorized API
operations only. See `docs/architecture.md` for the backend side; nothing there changed
except the additions below.

```
frontend/
├── app/                      # App Router pages
│   ├── page.tsx              # Executive Overview
│   ├── risk/page.tsx         # Revenue at Risk
│   ├── cases/[id]/page.tsx   # Case Detail
│   ├── escalations/page.tsx  # Escalation Queue (designed fresh)
│   ├── evaluation/page.tsx   # Batch Evaluation
│   └── audit/page.tsx        # Audit Trail (designed fresh)
├── components/
│   ├── layout/       # AppShell, Sidebar, TopBar, MobileNav
│   ├── metrics/       # MetricCard
│   ├── recovery-flow/ # RecoveryFlow (real data), RecoveryEngine3D (decorative)
│   ├── status/        # StatusBadge, Loading/Empty/ErrorState
│   ├── tables/         # CaseTable
│   └── timeline/       # CaseTimeline
├── lib/
│   ├── api/client.ts   # single typed fetch client, no scattered fetch() calls
│   ├── types/api.ts    # TypeScript types mirroring backend Pydantic schemas
│   ├── formatters/     # currency, percent, timestamp, case ID, enum labels
│   └── config/env.ts   # reads NEXT_PUBLIC_API_BASE_URL only
└── hooks/useApiData.ts # shared loading/error/data fetch hook
```

## Stitch Conversion

Source: `ui.razorpay.txt`, 7 concatenated HTML documents (see
`docs/frontend-integration-audit.md` for the full inventory). Consolidated to the
stronger of the two duplicate Executive Overview variants (the one with the integrated
Three.js hero), extracted design tokens into `tailwind.config.ts` + `app/globals.css`,
converted static HTML into typed React components, and rebuilt Escalation Queue and
Audit Trail from scratch in the same design system since no Stitch source existed for
either.

**Dropped from the Stitch source, deliberately:**
- The "Policy Strategy" column (Conservative Yield/Aggressive Recovery/etc.) — per your
  Decision 1, has no backend representation and was not fabricated.
- The TopBar search input — no backend search endpoint exists; a decorative control
  that didn't work was not shipped.
- All hardcoded demo values (₹12.84L, 63.6%, 1,284, example case IDs, the fake "execution
  log" terminal transcript) — every number in the running app comes from a real API call.

## Screen ↔ API Mapping

| Screen | Endpoint | Notes |
|---|---|---|
| Executive Overview | `GET /dashboard/summary` | New endpoint — real aggregation query, added this checkpoint |
| Revenue at Risk | `GET /cases?state=` | Filter tabs map 1:1 to `RecoveryState`, not Stitch's mixed diagnosis/state groupings |
| Case Detail | `GET /cases/{id}` | Extended schema — diagnosis/intervention/policy/tool/outcome + timeline |
| Escalation Queue | `GET /escalations?resolved=`, `POST /cases/{id}/escalations/{id}/resolve` | New list endpoint added |
| Batch Evaluation | `GET /evaluation` | Honest `available: false` state until Milestone M6 lands — no fabricated benchmark numbers |
| Audit Trail | `GET /audit-events?limit=` | New endpoint added — no cross-case feed existed before |

## Backend Changes Made This Checkpoint

- CORS middleware added to `backend/api/main.py` (allowed origins configurable via
  `RECOUP_CORS_ORIGINS`, defaults to `http://localhost:3000,http://127.0.0.1:3000`)
- `backend/api/routes/dashboard.py` — new, real DB aggregation, no fabricated numbers
- `backend/api/routes/escalations.py` — new, list + already-existing resolve endpoint
- `backend/api/routes/evaluation.py` — new, honest `available: false` stub pending M6
- `backend/api/routes/audit.py` — new, cross-case audit feed (added mid-checkpoint once
  the Audit Trail screen's real need became concrete)
- `backend/schemas/api_contracts.py` — extended `CaseDetail`, added
  `DashboardSummaryResponse`, `EscalationListResponse`, `EvaluationResponse`,
  `AuditEventFeedResponse` and related types
- **32/32 existing backend tests remain green** — nothing was weakened or deleted to
  make integration easier

## Environment / Running Locally

Backend:
```bash
cd backend && pip install -r requirements.txt
DATABASE_URL="sqlite:///./recoup.db" PYTHONPATH=.. python scripts/seed_dev_cases.py  # dev data
uvicorn backend.api.main:app --reload --port 8000
```

Frontend:
```bash
cd frontend && npm install
cp .env.example .env.local   # NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
npm run dev
```

## Mock Provider Behavior

There is no `MockDataProvider`/`BackendDataProvider` split in the shipped code, because
it turned out not to be needed: the real backend can be run locally in seconds (SQLite,
no external services beyond an optional LLM key), and `scripts/seed_dev_cases.py`
provides real, clearly-labeled development data through the actual pipeline rather than
a parallel mock layer. If a true mock becomes necessary later (e.g. frontend work
happening before a backend endpoint exists), the `ApiError`/`request()` pattern in
`lib/api/client.ts` is the natural seam to add one — not built preemptively.

## Known Limitations

- **Font optimization warning during build**: this sandbox's network egress doesn't
  include `fonts.googleapis.com`, so Next.js's font-stylesheet minifier logs a non-fatal
  warning at build time (build still succeeds). `next/font/google` was tried first (the
  better production pattern — self-hosted, no runtime request) but requires that same
  network access at build time and failed here; reverted to `<link>` tags, which build
  successfully. On a machine with normal internet access, switching back to
  `next/font/google` for Inter and JetBrains Mono is recommended.
- **Client-rendered data not visually screenshot-verified**: no headless browser was
  available in this pass to capture an actual rendered screenshot with populated data.
  Verified instead via: (a) the backend API independently tested and returning correct
  data against seeded rows, (b) TypeScript types enforcing the frontend/backend contract
  at compile time, (c) SSR shell confirmed error-free for every route via curl, showing
  the correct loading state (client components fetch after hydration, which curl can't
  execute). This is a real gap in *visual* verification, disclosed rather than implied.
- **Batch Evaluation is genuinely not available** — `backend/evaluation/metrics.py` is
  still an interface only (Milestone M6). The screen correctly shows this rather than
  fabricating comparison numbers.
- **No frontend automated tests** (Jest/Playwright) were added — verification this
  checkpoint relied on typecheck + lint + build + manual API/SSR checks, not an
  automated test suite. Flagged as a gap, not silently skipped.
- **`RecoveryEngine3D` is a simplified re-creation**, not a pixel-parity port of Stitch's
  more elaborate rings scene — documented as a deliberate scope decision in the
  component's own code comment.
