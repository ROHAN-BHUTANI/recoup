# Frontend Integration Audit (Phases A–C)

Performed before any code changes, per your stop condition. Both sides — the existing
repository and the complete uploaded `ui.razorpay.txt` — were inspected directly, not
assumed.

## 1. Current Backend Architecture

Unchanged since the Phase 3 completion report. Confirmed again just now:

- Modular monolith: `backend/{models,schemas,ai,policy_engine,tools,state_machine,audit,api,evaluation}`
- 14 SQLAlchemy models, SQLite dev / Postgres-compatible
- Policy engine + state machine fully implemented and tested
- **32/32 tests still passing** (re-ran before touching anything)
- **No git repository initialized yet** — `git status` returns "not a git repository." This
  predates this task; flagging it now because "Git Discipline" in your brief asks for a
  status snapshot, and there is no history to snapshot yet. Recommend initializing git as
  part of this phase so subsequent frontend changes are trackable.
- **No CORS middleware configured** on the FastAPI app — expected, since no frontend has
  existed until now. Needed before the frontend can call the API from a different origin
  in local dev.
- API routes (`/health`, `/batches`, `/cases/*`) exist as typed stubs; all except `/health`
  correctly return `501`, not fabricated data.

## 2. Current Frontend State

**Nothing exists.** No `frontend/` directory, no `package.json`, no Next.js/React anywhere
in the repository. This is a greenfield frontend build, not a modification of existing code.

## 3. Stitch Screens Discovered

The uploaded file is **7 concatenated standalone HTML documents** (confirmed by exact
`<!DOCTYPE html>`/`</html>` boundaries), not one cohesive app:

| # | Lines | Content | Notes |
|---|---|---|---|
| A | 2–421 | **Executive Overview** (v1, plain) | Hero metrics, fake SVG bar chart, 5-node recovery flow, opportunities table |
| B | 424–864 | **Revenue at Risk** | Filter tabs, 8-column data table, pagination footer |
| C | 867–1258 | **Case Detail** (`PAY-8420-X92`) | Vertical timeline, AI decision summary, evidence grid, summary sidebar |
| D | 1261–1559 | **Batch Evaluation** | Context grid, 4-strategy comparison table, "execution log" widget |
| E | 1562–1693 | Three.js decorative animation (`ANIMATION_7`) | Standalone demo, not a screen — real `three.js r125` (nested ring "engine" visual) |
| F | 1697–1850 | WebGL shader decorative animation (`ANIMATION_8`) | Standalone demo, not a screen — raw GLSL background |
| G | 1854–2555 | **Executive Overview (v2, duplicate)** | Same screen as A, but with `ANIMATION_7` mounted in the hero and `ANIMATION_8` as a full-page background shader |

**Two real gaps, not oversights on my part to fill in silently:** there is **no
Escalation Queue screen** and **no Audit Trail screen** anywhere in the file — both exist
only as sidebar nav links (`href="#"`) with no corresponding page content, across all four
document variants. Per your Screen Mapping section (which explicitly lists both as
required), these two will need to be **designed fresh**, in the same extracted design
system, not adapted from Stitch source that doesn't exist.

**Duplicate resolution:** Doc G (with the integrated Three.js hero + shader background) is
the stronger, more finished direction for Executive Overview and is what I'd consolidate
to, extracting the WebGL/shader pieces into isolated, independently-guarded components —
not because Doc A is discarded carelessly, but because keeping both would be exactly the
"unnecessary duplicate" your brief tells me to avoid.

## 4. Stitch Components Discovered (by screen)

- **Shared shell:** `Sidebar` (nav links, "New Recovery Case" button), `TopBar` (search,
  environment toggle, "Recovery Engine Active" pill, notification/avatar icons)
- **Overview:** 4 `MetricCard`s (one accented), a hand-drawn SVG "Recovery Performance"
  chart (baseline bars + Recoup trend line — currently entirely fake/decorative SVG, not a
  real charting library), a 5-node `RecoveryFlow` stepper, `HighValueOpportunitiesTable`
- **Revenue at Risk:** filter-tab bar, `CaseTable` (Case/Amount/Failure Type/Diagnosis/
  Confidence/Recommended Intervention/**Policy Strategy**/Current State), `Pagination`
- **Case Detail:** vertical vertical timeline (6 nodes: Risk Detected → Diagnosis →
  Intervention Proposed → Policy Approved → Execution → Recovery Confirmed), an "AI
  Decision Summary" glass panel with a single plain-language sentence (correctly no
  chain-of-thought — good sign, matches Constitution §11 already), a "Diagnostic Evidence"
  bento grid (Failure Category / Customer History / Previous Attempts), a sticky
  `CaseSummaryCard` sidebar
- **Batch Evaluation:** a 4-stat context grid (Batch ID, Seed, Cases Analyzed, Revenue at
  Risk), a 4-row strategy comparison table (Recoup Intelligent / Rules Only / Fixed
  Schedule / Retry Everything — this maps almost exactly to Phase 2 Section T's baselines),
  an "Execution Log" widget showing a fake terminal transcript of a reproducible run
- **Decorative:** `RecoveryEngine3D` (Three.js rings, mounted in Overview's hero),
  `BackgroundShader` (full-page WebGL gradient/trail effect)

## 5. Stitch Dependencies

- Tailwind via **CDN script** (`cdn.tailwindcss.com`), not a real build-time Tailwind config
  — must be converted to an actual `tailwind.config` for Next.js
- Google Fonts: Material Symbols Outlined, Inter, Geist, JetBrains Mono
- **`three.js r125`** loaded via `ajax.googleapis.com` CDN in `ANIMATION_7` — this is a real
  dependency, not a placeholder; will need `npm install three` (and likely
  `@react-three/fiber`/`@react-three/drei` for clean React lifecycle management, or a
  carefully-cleaned-up vanilla wrapper in a `useEffect`)
- Raw WebGL (no library) in `ANIMATION_8`

## 6. Existing API Endpoints

| Endpoint | Status |
|---|---|
| `GET /health` | Real, returns `200` |
| `POST /batches` | Stub, returns `501` |
| `GET /batches/{id}/metrics` | Stub, returns `501` |
| `GET /cases` | Stub, returns `501` |
| `GET /cases/{id}` | Stub, returns `501` |
| `POST /cases/{id}/escalations/{id}/resolve` | Stub, returns `501` |

## 7. API Endpoints Required Per Screen

| Screen | Endpoint(s) needed | Exists? |
|---|---|---|
| Executive Overview | A dashboard-summary endpoint (revenue at risk, recovered, recovery rate, cases recovered/flagged, recovery-flow stage counts, opportunities list) | **No** — closest existing is `GET /batches/{id}/metrics`, which is batch-scoped, not a "current state across the active batch" summary. Needs either a small new endpoint or the frontend composing `/batches/{id}/metrics` + `/cases?state=...` — smallest-change analysis below. |
| Revenue at Risk | `GET /cases?state=&batch_id=` | Yes (stub) |
| Case Detail | `GET /cases/{id}` (must include diagnosis, intervention, policy decision, tool execution, outcome, and audit timeline) | Yes (stub) — but current `CaseDetail` Pydantic schema (Section 8 below) is thinner than what this screen needs |
| Escalation Queue | A list-escalations endpoint + `POST /cases/{id}/escalations/{id}/resolve` | Resolve exists (stub); **no list-escalations endpoint exists at all** |
| Batch Evaluation | An evaluation/comparison endpoint returning per-strategy metrics | **No** — `backend/evaluation/metrics.py` is an interface only (Milestone M6), and there's no route exposing it yet |
| Audit Trail | Either reuse `GET /cases/{id}`'s timeline, or a dedicated cross-case audit feed | Partially — case-scoped only right now |

## 8. UI Field ↔ Backend Field Mapping (and mismatches)

| UI field | Backend equivalent | Match? |
|---|---|---|
| Case ID (`RC-9982`) | `RecoveryCase.id` | ✅ (format differs — cosmetic) |
| Amount | `Payment.amount` | ✅ but **currency is inconsistent in the Stitch source itself** — Overview/Case Detail use `₹`, the Revenue-at-Risk table uses `$`. Real data will be `₹` per `Payment.currency` default; this is a Stitch authoring inconsistency to fix, not a backend gap. |
| Failure Type (badge: Soft Decline/Instrument/Terminal/Transient) | Closest is `DiagnosisCategory`, but the badge groupings don't line up 1:1 (e.g. "Instrument" ~ `expired_instrument`, "Terminal" ~ `hard_decline`, but "Soft Decline" and "Transient" each span multiple categories) | ⚠️ Needs a defined mapping function, not a new backend field |
| Diagnosis text ("NSF - High Prob. Replenish") | `Diagnosis.rationale_summary` | ✅ conceptually, wording will differ (that's fine — it's supposed to be the real model output) |
| Confidence % | `Diagnosis.confidence` | ✅ |
| Recommended Intervention ("Smart Retry (T+24h)") | `Intervention.action` (closed enum) | ⚠️ Stitch shows enum-adjacent but more descriptive/marketing-flavored labels ("Smart Retry", "Network Token Update") than the actual 6-value enum (`immediate_retry`, `delayed_retry`, etc.) — needs a display-label mapping, not a backend change |
| **"Policy Strategy" column** ("Conservative Yield" / "Aggressive Recovery" / "Risk Mitigation" / "Default Priority") | **Nothing in the backend models corresponds to this at all** | ❌ **Real gap.** This looks like a Stitch-invented concept (a named strategy profile) that doesn't exist anywhere in Phase 2's data model or policy engine. This is the clearest case of "the UI implies richer backend data than exists" — flagged as a decision point below, not something to silently fabricate in the frontend. |
| Current State (Queued/Processing/Suspended/Recovered) | `RecoveryCase.state` (`RecoveryState` enum) | ⚠️ Close but not identical — e.g. "Suspended" isn't one of the 10 actual `RecoveryState` values; needs a display mapping from real states, not a new state |
| Timeline node labels (Risk Detected/Diagnosis/Intervention Proposed/Policy Approved/Execution/Recovery Confirmed) | `AuditEventType` enum values | ✅ Very close 1:1 mapping already — good sign |
| "AI Decision Summary" sentence | `Diagnosis.rationale_summary` + `Intervention.rationale_summary` combined | ✅ |
| Strategy comparison table (Recoup/Rules Only/Fixed Schedule/Retry Everything) | `BatchRun.strategy` + `BatchMetrics` | ✅ Matches Phase 2 Section T almost exactly — strong alignment |

## 9. Gaps (consolidated)

1. **No Escalation Queue or Audit Trail screen exists in Stitch** — must design fresh
2. **"Policy Strategy" has no backend representation** — decision needed (Section 11)
3. No dashboard-summary endpoint for Executive Overview
4. No list-escalations endpoint
5. No evaluation/comparison endpoint wired to `backend/evaluation/metrics.py`
6. `CaseDetail` API schema (`backend/schemas/api_contracts.py`) is thinner than the Case
   Detail screen needs (no diagnosis/intervention/policy/tool/outcome breakdown, only a
   generic timeline)
7. Currency inconsistency in Stitch source (₹ vs $) needs a single decision (₹, matching
   `Payment.currency` default)
8. No CORS middleware on the FastAPI app
9. No git repository initialized
10. Several buttons are currently decorative in the Stitch source with no backend action
    behind them at all: "Execute Batch Recovery," "Export Data," "View Logs," "Export"
    (Case Detail), "Share Report," "Export Full Report." Per your Interaction Requirements,
    these must not ship as fake-working buttons — each needs either a real wired action, or
    to be explicitly disabled/hidden with a clear reason, and that decision documented.
11. Tailwind is CDN-based in Stitch source, not a real project config
12. No frontend tests, obviously, since no frontend exists

## 10. Risks

1. **Scope size** — this is a large amount of visual surface (4 screens + 2 new ones + a
   design-token extraction + a real Three.js integration) relative to the "rapid MVP first"
   principle from Phase 2 approval. Recommend sequencing so a working, real-data version of
   each screen lands before any WebGL/shader polish, not the reverse.
2. **"Policy Strategy" risk** — if I invent this in the frontend to match Stitch's visual,
   that's exactly the "duplicate business logic in the frontend" your brief forbids. It has
   to be resolved as a backend decision (add a real, computed-or-stored field) or dropped
   from the UI, not faked client-side.
3. **WebGL/performance/accessibility risk** — real `three.js` scene + raw shader background
   running simultaneously; needs `prefers-reduced-motion` handling, WebGL-context-lost
   handling, and proper cleanup on unmount to avoid the memory leaks your brief specifically
   warns about.
4. **Currency/formatting inconsistency** carried over from Stitch if not caught early.
5. **Hardcoded demo values are extensive** (₹12.84L, 63.6%, 1,284, EVAL-2023-Q4-ALPHA, RC-99xx
   case IDs, etc.) — stripping all of them without accidentally also stripping the *visual
   structure* they sit in requires care, not a blanket search-replace.
6. **No git history yet** — recommend initializing before further changes so this
   integration is reviewable as a diff, not one undifferentiated drop.

## 11. Proposed Integration Plan

**Backend contract decisions (smallest-change approach, per your "Backend Contract
Integrity" section):**

- **Policy Strategy:** drop it from MVP UI rather than inventing backend state for a
  concept Phase 2 never specified — unless you'd rather I add a real, derived `strategy_label`
  computed from existing policy-decision data (documented as a genuine backend contract
  addition, not a frontend fabrication). **Recommending drop-from-MVP; flagging for your
  call.**
- **Dashboard summary:** add one real endpoint, `GET /dashboard/summary` (or fold into an
  optional `batch_id`-less variant of the metrics endpoint) — smaller than the alternative
  (frontend stitching together multiple calls and computing aggregates client-side, which
  would itself be business-logic duplication).
- **Escalations list:** add `GET /escalations?state=` — a small, obviously-needed addition,
  not currently in the Phase 2 contract but implied by the screen existing at all.
- **Evaluation endpoint:** add `GET /evaluation/{batch_seed}` wired to
  `backend/evaluation/metrics.py` once M6 logic exists — until then, screen shows the
  explicit "not available yet" state your brief specifies.
- **`CaseDetail` schema:** extend (not replace) with typed diagnosis/intervention/policy/tool/
  outcome fields alongside the existing timeline.

**Sequence (adapting your Phase A–P to what's actually needed):**

1. Initialize git; add CORS middleware; scaffold `frontend/` (Next.js + TS + Tailwind, real
   config translated from Stitch's CDN config)
2. Extract design tokens (colors, spacing, radii, typography from Stitch's Tailwind config
   block) into the real `tailwind.config.ts` + a small `globals.css`
3. Build shared shell (`AppShell`, `Sidebar`, `TopBar`) and common primitives
   (`LoadingState`, `EmptyState`, `ErrorState`, `StatusBadge`, formatters)
4. Typed API client (`lib/api/client.ts` + domain functions)
5. Wire screens in this order, real data at each step, no screen left half-fake:
   Revenue at Risk → Case Detail → Executive Overview (needs the new summary endpoint) →
   Escalation Queue (new screen, new endpoint) → Batch Evaluation (explicit "not available"
   until M6 lands) → Audit Trail (new screen, reuses case-timeline data at the
   cross-case level)
6. Extract and isolate `RecoveryEngine3D` and `BackgroundShader` as their own components
   with reduced-motion/WebGL-unavailable handling, wired in last, decorative-only
7. Responsive/accessibility pass, then visual regression pass against the Stitch source
8. Full verification: existing 32 backend tests still green + new frontend checks

**Exact files I expect to create:** `frontend/` (full Next.js app: `app/`, `components/`,
`lib/`, `hooks/`), plus backend additions — `backend/api/routes/dashboard.py`,
`backend/api/routes/escalations.py`, `backend/api/routes/evaluation.py`, an extended
`CaseDetail` schema in `backend/schemas/api_contracts.py`, CORS config in
`backend/api/main.py`, and `docs/frontend-integration.md`. **Exact files I expect to
modify:** `backend/api/main.py` (CORS + new routers), `backend/schemas/api_contracts.py`
(extend, not replace).

I'm stopping here per your instruction. Two things I'd like your call on before I write
any code:

1. **"Policy Strategy"** — drop from MVP UI, or should I add a real backend field for it?
2. Are you fine with the **two new screens (Escalation Queue, Audit Trail) being designed
   fresh** in the extracted Stitch design system, since no Stitch source exists for either?
