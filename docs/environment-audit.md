# Phase 3 — Environment & Tool Availability Audit

Performed by actually running commands in the build environment, not assumed.

## Runtime versions (verified)

| Component | Version | Status |
|---|---|---|
| Python | 3.12.3 | ✅ available |
| pip | 24.0 | ✅ available |
| Node.js | v22.22.2 | ✅ available (needed at M5, frontend) |
| npm | 10.9.7 | ✅ available |
| Git | 2.43.0 | ✅ available |
| PostgreSQL (`psql`) | — | ❌ not installed in this sandbox |
| Docker | — | ❌ not available in this sandbox |

## Python dependencies (verified by actual install)

`fastapi`, `sqlalchemy`, `pydantic`, `pytest`, `uvicorn`, `anthropic` all installed
cleanly via `pip install ... --break-system-packages` and imported successfully:

```
fastapi 0.141.1
sqlalchemy 2.0.52
pydantic 2.13.4
anthropic 1.0.0
```

`alembic` was intentionally **not** added yet — see "Migrations" below.

## Database

**No PostgreSQL server is available in this sandbox.** This does not change the
approved architecture (Postgres remains the target production database per Phase 2),
but it does change what can be *verified here, today*:

- Local development and this assistant's own test runs use **SQLite** via the same
  SQLAlchemy models, with a `DATABASE_URL` environment variable controlling which
  backend is used (`sqlite:///./recoup.db` by default, `postgresql://...` in
  production/real deployment).
- SQLAlchemy Core/ORM is written in a Postgres-compatible way (no SQLite-only types),
  so switching `DATABASE_URL` should not require model changes. This claim will be
  re-verified once a real Postgres instance is available to you (e.g., on your own
  machine or via `docker-compose`, which this sandbox cannot run to test).
- **Migrations:** Alembic is the intended tool (per Phase 2 default stack reasoning),
  but is deferred until the schema stabilizes past M1, to avoid generating and
  discarding migration files while the model is still moving. Until then, tests use
  `Base.metadata.create_all()` for a disposable SQLite database per test run — this is
  a normal, disclosed engineering shortcut for early development, not a claim that
  migrations are done.

## LLM / AI provider

**No `ANTHROPIC_API_KEY` (or equivalent) is present in this sandbox's environment.**
This is expected — this assistant does not have standing credentials to call the
Anthropic API as a backend service from this container, and none should be fabricated
or assumed.

Consequence for architecture (not a scope change, a design requirement already
implied by Phase 2 Section Y): the AI layer **must** be built behind a
`ModelProvider` interface with at least two implementations:

1. `FakeProvider` — fully deterministic, seeded, returns valid structured outputs
   without any network call. This is what all tests in this sandbox run against, and
   it is what makes the whole pipeline testable and reproducible without a live key.
2. `AnthropicProvider` — real implementation, used only when you run the project
   yourself with your own `ANTHROPIC_API_KEY`. `api.anthropic.com` is confirmed
   reachable from this sandbox's network allowlist, but reachability alone doesn't
   substitute for a real credential, which this session does not have and will not
   fabricate.

This means: **every number in this assistant's own test runs and any batch/demo I
generate here is produced via `FakeProvider`**, and this must be disclosed rather than
presented as "real LLM-backed results," until you run it yourself with a real key.

## Stitch

No Stitch tool/connector is available to this assistant directly — Stitch prompts were
authored in Phase 2 (Section W) for you to run manually in the actual Stitch product;
this assistant does not have programmatic access to Stitch itself. Frontend
implementation (M5) will adapt whatever Stitch produces into the Next.js codebase, per
Constitution §9 — it will not blindly paste Stitch's generated code.

## Graphify

Re-confirmed at the start of Phase 3, per your instruction to verify rather than skip:
`tool_search` and `search_mcp_registry` were queried again for Graphify — still not
present as a connected tool in this session. Filesystem check for a local Graphify
installation also returned nothing. Status unchanged from Phase 2: **optional,
unverified, not required, not adopted into the architecture.** No further action taken
here; this will only be revisited if you connect it in a session where it's available.

## Network

Outbound network from this sandbox's bash tool is restricted to an explicit allowlist
(package registries + `api.anthropic.com`, `api.github.com`, etc.). No arbitrary
outbound calls (e.g., to a real Razorpay sandbox) are possible from here even if
credentials existed — real Razorpay API integration, if pursued, must be tested by you
in your own environment, not inside this assistant's sandbox.

## Net effect on Phase 3 execution

None of the above blocks architecture implementation. It does mean:

- All code in this repository must run correctly against SQLite + `FakeProvider` with
  zero external dependencies, so that both this assistant and you can verify it works.
- Postgres and a real LLM key are swap-in upgrades via environment variables, not
  required to validate the architecture.
- Any claim of "tested" in this document means "tested in this sandbox, against SQLite
  and FakeProvider" — this is stated explicitly wherever it matters, rather than
  implied.
