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
| `backend/api/` | 🔶 (M4) | Health check works; batch/case routes return 501, not fabricated data |
| `backend/evaluation/` | 🔶 (M6) | Interface defined, implementation pending |
| `data/generator/` | ⬜ (M1) | Not yet started — see Next Milestone below |
| Frontend | ⬜ (M5) | Not yet started |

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

Postgres-compatible SQLAlchemy models, run against SQLite in this sandbox (no Postgres
server available — `docs/environment-audit.md`). Switching is a single `DATABASE_URL`
change; no model code should need to change. Not yet verified against a real Postgres
instance — that verification is on you or a future session with Postgres available.

Migrations: Alembic is the intended tool, deliberately not wired in yet — the schema is
still moving (M1 will likely add generator-specific fields). Introducing Alembic now
would mean generating and discarding migrations. `Base.metadata.create_all()` is used for
all current testing, disclosed as a temporary approach, not a finished migrations story.

## 6. Licensing note

`LICENSE` in this repository is MIT — **[DESIGN ASSUMPTION]**, chosen because Phase 1
marked exact licensing rules as `[REQUIRES OFFICIAL SOURCE]` (unconfirmed) and a
permissive license is a safe, common default for a public buildathon repo. Change this
if Razorpay's actual rules specify otherwise.

## 7. What is NOT yet built (honest list)

- Synthetic data generator (Milestone M1) — nothing in this repo currently produces a
  batch; the pipeline has been proven correct on one hand-constructed case
  (`tests/integration/test_full_lifecycle.py`), not yet on a generated batch.
- Full orchestration wiring the API endpoints to the pipeline (Milestone M4) — routes
  currently return `501`, honestly, rather than fake data.
- Evaluation/baseline comparison logic (Milestone M6) — interface only.
- Frontend (Milestone M5) — not started.
- Alembic migrations — deferred by design until M1 stabilizes the schema.
- `AnthropicProvider` real logic — stub only, untested against a live key from this
  session.
