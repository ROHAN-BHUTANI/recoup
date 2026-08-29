# Recoup — Architecture

**Status key used throughout:** ✅ Implemented & tested in this repo · 🔶 Interface defined, logic pending (milestone noted) · ⬜ Not started

## 1. System Architecture

```mermaid
graph TD
  A[Ingestion module] --> B[Diagnosis module<br/>rules + LLM]
  B --> C[Decision module<br/>intervention proposal]
  C --> D[Policy Engine<br/>deterministic]
  D -->|approve| E[Tool Execution module]
  D -->|reject| F[State Machine:<br/>ESCALATED / STOPPED]
  E --> G[Outcome Handler]
  G --> H[State Machine]
  H --> I[(Database: SQLite dev / PostgreSQL prod)]
  I --> J[Audit/Metrics API]
  J --> K[Frontend]
```

Modular monolith (Phase 1 Option 1, approved). Single FastAPI service, internally
separated by module boundary — no microservices, per Constitution §8.

| Module | Status | Notes |
|---|---|---|
| `backend/models/` | ✅ | 14 tables, all created and verified against SQLite |
| `backend/schemas/` | ✅ | AI contracts (closed-enum, validated) + API contracts |
| `backend/ai/provider.py` | ✅ FakeProvider · 🔶 AnthropicProvider (M3) | See "AI Provider Interface" below |
| `backend/policy_engine/` | ✅ | Fully implemented, 9 unit tests + 8 adversarial tests passing |
| `backend/state_machine/` | ✅ | Full transition table, 9 unit tests passing |
| `backend/tools/` | ✅ | 5 typed tools + total-function registry |
| `backend/audit/` | ✅ | Structured event logger |
| `backend/api/` | ✅ (data routes) · 🔶 batch orchestration (M4) | Dashboard, cases, escalations, audit, evaluation endpoints serve real DB data; `POST /batches` and `GET /batches/{id}/metrics` return 501 honestly |
| `backend/evaluation/` | 🔶 (M6) | Interface defined, implementation pending |
| `data/generator/` | ⬜ (M1) | Not yet started — see Next Milestone below |
| Frontend | ✅ | Next.js 14 dashboard deployed on Vercel — 6 pages: overview, revenue-at-risk, case detail, escalation queue, evaluation, audit trail |

## 2. Agent Flow (LLM never has financial authority)

```mermaid
sequenceDiagram
  participant P as Payment Event
  participant D as Diagnosis (rules/LLM)
  participant Dec as Decision (LLM)
  participant Pol as Policy Engine
  participant T as Tool
  P->>D: raw failure signal + context
  D->>Dec: diagnosis category
  Dec->>Pol: proposed action
  Pol-->>Pol: eligibility/limit/threshold checks
  alt approved
    Pol->>T: authorize execution
    T-->>Pol: result
  else rejected
    Pol->>Pol: transition to STOPPED/ESCALATED
  end
```

**Structural enforcement, not just convention:** `ModelProvider` (backend/ai/provider.py)
has no import of, or reference to, `backend/tools/` or `backend/policy_engine/` — there
is no code path from AI output straight to execution. The only bridge is
`PolicyEngine.evaluate()`, which lives in a separate module and is the sole thing with
authority to approve. This was verified, not just asserted: see
`tests/guardrail_adversarial/test_guardrails.py::test_unauthorized_tool_call_bypassing_policy_engine_is_structurally_impossible`
and `::test_malformed_ai_output_none_cannot_directly_execute_a_tool`.

## 3. State Machine

See `backend/state_machine/machine.py` for the authoritative transition table (matches
Phase 2 Section Q). Rendered as a state diagram:

```mermaid
stateDiagram-v2
  [*] --> NEW
  NEW --> RISK_DETECTED
  RISK_DETECTED --> DIAGNOSING
  DIAGNOSING --> INTERVENTION_PROPOSED
  INTERVENTION_PROPOSED --> POLICY_CHECK
  POLICY_CHECK --> EXECUTING: approved
  POLICY_CHECK --> STOPPED: rejected (limit/ineligible)
  POLICY_CHECK --> ESCALATED: rejected (amount/ambiguous)
  EXECUTING --> OUTCOME_RECEIVED
  OUTCOME_RECEIVED --> RECOVERED: success
  OUTCOME_RECEIVED --> DIAGNOSING: retryable
  OUTCOME_RECEIVED --> STOPPED: limit reached
  OUTCOME_RECEIVED --> ESCALATED: human required
  ESCALATED --> RECOVERED: human resolves
  ESCALATED --> WRITTEN_OFF: human resolves
  RECOVERED --> [*]
  STOPPED --> [*]
  WRITTEN_OFF --> [*]
```

## 4. AI Provider Interface

`backend/ai/provider.py` defines `ModelProvider` (abstract), with two implementations:

- **`FakeProvider`** — deterministic, seeded, zero network calls. Used by every test in
  this repository (see `docs/environment-audit.md` — no `ANTHROPIC_API_KEY` is available
  in the build sandbox). Maps failure codes to diagnoses via a fixed lookup table,
  mirroring what a well-prompted LLM should converge on.
- **`AnthropicProvider`** — real implementation. Structurally complete (constructor,
  method signatures, error-handling contract) but `diagnose()`/`propose_intervention()`
  raise `NotImplementedError` pending Milestone M3, where the actual prompt template and
  structured-output validation will be written and tested against a real key — **by
  you**, since this sandbox has none.

Both implementations return the same `DiagnosisProposal`/`InterventionProposal` Pydantic
schemas, so nothing downstream needs to know which provider produced them.

## 5. Database

Postgres-compatible SQLAlchemy models. Local development uses SQLite (`sqlite:///./recoup.db`
by default); production on Render uses PostgreSQL via the `DATABASE_URL` environment variable.
Both backends are verified and serving live data.

Schema creation uses `Base.metadata.create_all()` (idempotent `CREATE TABLE IF NOT EXISTS`),
called on every startup via the FastAPI `lifespan` hook. Alembic is listed as a dependency
but not yet wired in — migrations will be introduced once the schema stabilizes past M1.

## 6. Licensing note

`LICENSE` in this repository is MIT — **[DESIGN ASSUMPTION]**, chosen because Phase 1
marked exact licensing rules as `[REQUIRES OFFICIAL SOURCE]` (unconfirmed) and a
permissive license is a safe, common default for a public buildathon repo. Change this
if Razorpay's actual rules specify otherwise.

## 7. What is NOT yet built (honest list)

- Synthetic data generator (Milestone M1) — `data/generator/` is an empty package.
  The five development cases in the demo are created by `scripts/seed_dev_cases.py`,
  which runs each case through the real pipeline, but a full seeded batch generator
  does not yet exist.
- Batch orchestration (Milestone M4) — `POST /batches` and `GET /batches/{id}/metrics`
  return HTTP 501 honestly. All other API routes (dashboard, cases, escalations,
  audit, evaluation) serve real data from the database.
- Evaluation/baseline comparison logic (Milestone M6) — interface defined in
  `backend/evaluation/metrics.py`; `GET /evaluation` returns `available: false` with
  an honest explanation. No evaluation has been run.
- `AnthropicProvider` real logic (Milestone M3) — structurally complete but
  `diagnose()`/`propose_intervention()` raise `NotImplementedError`. Production runs
  the deterministic `FakeProvider`. No trained ML model exists.
- Alembic migrations — deferred by design until M1 stabilizes the schema.
