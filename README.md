# Recoup

A bounded AI agent for the Razorpay AI Buildathon — Track 3 (AI Revenue Recovery).

Recoup diagnoses why a payment is degrading or failing, proposes a bounded recovery
intervention, validates that proposal against a deterministic policy engine, executes
only what the policy approves, and measures — reproducibly, across a batch — how much
revenue was actually recovered, compared against three deterministic baselines.

**Direction:** A — Payment degradation → root cause → recovery action
**Architecture:** Modular monolith (FastAPI + SQLAlchemy + a single deployable service)
**Status:** Architecture foundation (Phase 3). Core recovery loop and full feature set
are being built milestone by milestone — see `docs/architecture.md` for the plan.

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

## Repository structure

See `docs/architecture.md` for the full module map and data flow diagrams.

## Reproducibility

Every batch run is seeded. `scripts/run_batch.sh` and `scripts/run_evaluation.sh`
reproduce the exact same numbers shown in the demo — see `docs/evaluation.md`
(added at milestone M6).
