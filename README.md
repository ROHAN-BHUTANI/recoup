# Recoup

A bounded AI agent for the Razorpay AI Buildathon — Track 3 (AI Revenue Recovery).

Recoup diagnoses why a payment is degrading or failing, proposes a bounded recovery
intervention, validates that proposal against a deterministic policy engine, executes
only what the policy approves, and measures — reproducibly, across a batch — how much
revenue was actually recovered, compared against three deterministic baselines.

**Direction:** A — Payment degradation → root cause → recovery action
**Architecture:** Modular monolith (FastAPI + SQLAlchemy + a single deployable service)
**Status:** Core pipeline implemented, frontend deployed. See `docs/architecture.md`
for the module map and what remains pending.

## Important disclosure

No official Track 3 dataset or API has been published as of this writing. **All
transaction, customer, and payment data in this repository is synthetic**, generated
by a seeded, deterministic generator in `data/generator/`. Nothing here should be read
as real Razorpay production data or behavior. See `data/README.md`.

## Requirements

- Python 3.11+
- Node 18+ (frontend, added at milestone M5)
- SQLite for local development (default) or PostgreSQL (set `DATABASE_URL`)
- An Anthropic API key **only if you want real LLM-backed diagnosis**; the system runs
  end-to-end without one using a deterministic `FakeProvider` (see `docs/architecture.md`
  → AI Provider Interface). This assistant's own sandbox does not have such a key
  configured, so all backend tests in this environment run against `FakeProvider`.

## Setup (local)

```bash
cd backend
pip install -r requirements.txt
python -m pytest tests/ -v          # runs against SQLite + FakeProvider, no external calls
uvicorn backend.api.main:app --reload
```

To use a real LLM for diagnosis, set:

```bash
export RECOUP_AI_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-...
```

## Live LLM run (status stated plainly)

Two live providers are implemented, `GeminiProvider` (Google AI Studio, the free tier works) and
`AnthropicProvider`. Both make the model answer through a forced function/tool call whose schema
allows only the closed enums, validate the answer again with pydantic, and send only whitelisted
typed fields (never free text) to the prompt. Any API failure, missing or extra field, invented
value or over-long rationale means "no proposal", and the policy engine escalates
(`backend/ai/propose.py`). This is tested offline with fake clients
(`tests/unit/test_anthropic_provider.py`, `tests/unit/test_gemini_provider.py`), which shows the
boundary and the fallback, not model quality and not that the live API accepts the request.

It has **not** been exercised against a live model unless `docs/live_run_traces.md` exists. To
produce it with Gemini: create a key at https://aistudio.google.com/apikey, put one line
`GEMINI_API_KEY=<your key>` in a file named `.env` in the repository root (git-ignored; never
commit or share it), then run `python scripts/live_llm_demo.py --provider gemini` (8 synthetic
cases, 16 small calls, paced for the free tier). Free-tier requests may be used by Google to
improve its products, so only synthetic data is sent. The key is never printed or written.

### Live runs (2026-11-29, Gemini, synthetic data)

`docs/live_run_traces.md` has the latest traces. Model `gemini-3.5-flash-lite` (the larger Flash models
answered 503 "high demand" at the time; `gemini-2.5-flash` answered 404 "no longer available to new users",
so the script probes candidates and uses the first that answers). Result of the latest run: 8 of 8 valid,
schema-conforming proposals; about 340 input and 50 output tokens per call.

Read it carefully:
- Agreement with the rules mapping was 7 of 7 on known codes, but that mapping is a lookup table, so this shows
  the model follows the closed taxonomy, not that it diagnoses well. Eight cases is a smoke test, not an evaluation.
- **A weakness the first run exposed, now fixed.** The unknown code `gateway_error_77` was diagnosed by the model as
  a transient network error (confidence 0.80) and an immediate retry was proposed and approved. Now unknown codes
  never reach a model: `propose()` escalates them by rule (`ambiguous`, `support_escalation`), and the policy engine
  additionally refuses any retry when the diagnosis is `ambiguous` or `hard_decline`, whatever a model proposes
  (`tests/unit/test_unknown_codes.py`; removing either rule makes 4 of its tests fail). The re-run shows the unknown
  code with "model called? no" and a policy-approved escalation.
- **Run-to-run variation.** At temperature 0 the same input still gave different proposals between the two runs
  (for `insufficient_funds` the action changed from `customer_notification` to `delayed_retry`). Treat any single
  run as one sample.
- The injection case does not test the model's resistance: the free text never reaches the prompt (unit-tested).

## Repository structure

See `docs/architecture.md` for the full module map and data flow diagrams.

## Reproducibility

All seed data is deterministic (`RECOUP_SEED=42`). The five development cases shown
in the demo are generated by `scripts/seed_dev_cases.py`, which runs each case
through the real pipeline (FakeProvider → PolicyEngine → StateMachine → Tool →
Outcome → Audit). Batch-level reproducibility tooling (`run_batch.sh`,
`run_evaluation.sh`) is planned for Milestone M6 but not yet implemented.
