# Razorpay AI Buildathon — Track 3 (AI Revenue Recovery)
## Phase 1: Requirements Analysis & Architecture Options

**Source of record:** https://razorpay.com/buildathon/ (fetched and verified word-for-word against Track 3 section)
**Gate status:** Phase 0 passed. This document is the Phase 1 deliverable. No application code has been written. No repository has been initialized.

---

## 1. Requirements Extraction

### A. EXPLICIT REQUIREMENTS (directly stated on the official page)

| ID | Requirement |
|---|---|
| OFFICIAL-01 | Build an **agent** — not a passive dashboard or classifier alone. |
| OFFICIAL-02 | The agent must **detect revenue at risk**. |
| OFFICIAL-03 | The agent must **determine the right intervention** (i.e., a decision step, not a fixed rule per failure type). |
| OFFICIAL-04 | The agent must **execute a bounded recovery workflow** — "bounded" is explicit language, meaning constrained/guarded action, not open-ended autonomy. |
| OFFICIAL-05 | Scope explicitly spans: payment failures, checkout abandonment, and overdue receivables (three distinct revenue-leakage moments named in the rationale). |
| OFFICIAL-06 | Judging bar requires **measured money recovered across a batch** — a single success story is explicitly insufficient. |
| OFFICIAL-07 | Judging bar requires **compliant escalation** — implying escalation must follow some legible policy, not ad hoc. |
| OFFICIAL-08 | Judging bar requires **stopping rules** — the agent must be shown to stop, not just act. |
| OFFICIAL-09 | Judging bar requires an **audit trail**. |
| OFFICIAL-10 | Submission requires a **public GitHub repository**. |
| OFFICIAL-11 | Submission requires a **5-minute pitch video**. |
| OFFICIAL-12 | Submission requires **showing the architecture**. |
| OFFICIAL-13 | Program is **student-only**; no resume screening; shortlisting is signal-based, leading to a panel. |
| OFFICIAL-14 | Internship is **6 or 12 months**, in-person, **Bangalore, from September**, ₹75,000/month stipend. |

### B. IMPLIED REQUIREMENTS (engineering inference, not stated verbatim)

| ID | Inference | Reasoning |
|---|---|---|
| IMPLIED-01 | The system needs a defined **policy/guardrail layer separate from the LLM**. | "Bounded" + "compliant escalation" + "stopping rules" only mean something if there's an enforceable policy the agent can't talk its way around. |
| IMPLIED-02 | A **batch of transactions/cases** (not one demo transaction) must exist and be processed. | "Measured...across a batch" requires plural, comparable cases. |
| IMPLIED-03 | Some form of **before/after financial metric** must be computed and shown (e.g., revenue recovered, recovery rate). | "Measured money recovered" implies a quantifiable before-state and after-state. |
| IMPLIED-04 | The **audit trail must be inspectable in the demo**, not just theoretically logged in a database no one shows. | Judging is via a 5-minute video + repo; unshown data doesn't count for evaluation. |
| IMPLIED-05 | At least one **realistic failure/rejection/escalation case** should appear, not only success cases. | Consistent with Track 1's explicit "one failure handled gracefully" bar, and general credibility of "compliant escalation." |
| IMPLIED-06 | Synthetic data will very likely be required, since no dataset is published and Razorpay test-mode APIs (per Track 1's language) don't fabricate months of payment-failure history. | Reasonable inference, not confirmed. |

### C. OPTIONAL OPPORTUNITIES (suggested via examples, not required)

- Any one of the seven listed example directions (Payment degradation, Checkout drop-off, Failed-subscription, B2B receivables, Mandate retry, Hinglish voice, Promise-to-pay).
- Voice/multilingual interaction (only one example direction touches this).
- Use of actual Razorpay test-mode APIs (implied as available/expected by analogy to Track 1's explicit mention of "Razorpay test-mode APIs," though Track 3's text doesn't repeat that phrase).

### D. UNKNOWN / REQUIRES OFFICIAL SOURCE

- Exact dataset or data source, if any is provided
- Exact evaluation dataset/methodology used by judges
- Exact required Razorpay API endpoints and whether test-mode credentials are provided or self-registered
- Exact sandbox/credential provisioning process
- Team-size rules (solo vs. team submission)
- AI-provider restrictions (can you use any LLM API, or must it be a specific one)
- Licensing rules for the repo
- Exact deadline / submission cutoff timestamp
- Exact video hosting requirements (YouTube unlisted? Loom? file upload?)
- Repository visibility requirements beyond "public repo"
- Judging weight percentages across criteria
- Infrastructure/deployment requirements (must it be live-hosted, or is local demo acceptable?)
- Restrictions on synthetic data use
- Rules on use of AI coding tools (Claude Code, etc.) in submission — no stated restriction found, but not explicitly permitted either

**[REQUIRES OFFICIAL SOURCE]** applies to all of the above. Nothing here should be treated as fact until Razorpay publishes it or you receive it directly (email, dashboard, Discord, etc.).

---

## 2. Requirements Traceability Matrix

| Requirement | Source | Evidence | Priority | Implementation Implication | Verification Method |
|---|---|---|---|---|---|
| Build an agent | OFFICIAL-01 | "Build an agent that detects..." | P0 | Needs explicit agent loop, not a script | Demo shows observe→decide→act cycle |
| Detect revenue at risk | OFFICIAL-02 | same sentence | P0 | Needs a detection/classification stage on transaction-level data | Precision/recall or rule-trace on batch |
| Determine right intervention | OFFICIAL-03 | same sentence | P0 | Needs an explicit decision step mapping risk type → intervention type | Decision log per case, traceable to policy |
| Bounded recovery workflow | OFFICIAL-04 | same sentence | P0 | Needs typed tools + policy engine, not free LLM→API calls | Guardrail test suite (Section 10) |
| Spans failures/abandonment/receivables | OFFICIAL-05 | rationale paragraph | P1 (scope decision) | Choose ONE sub-domain deeply rather than all three shallowly (see Section 3) | Direction comparison scoring |
| Measured money recovered across batch | OFFICIAL-06 | "the bar" paragraph | P0 | Needs ≥1 batch run (50+ synthetic cases recommended by analogy to Track 4's stated "50+ record batch") with computed $ recovered pre/post | Metrics dashboard + reproducible script |
| Compliant escalation | OFFICIAL-07 | "the bar" paragraph | P0 | Needs defined escalation triggers/thresholds and a visible escalation path in ≥1 demo case | Escalation test case in demo |
| Stopping rules | OFFICIAL-08 | "the bar" paragraph | P0 | Needs max-retry/cooldown/termination logic, testable independently of LLM | Adversarial test: max-retry-reached scenario |
| Audit trail | OFFICIAL-09 | "the bar" paragraph | P0 | Needs structured, queryable event log surfaced in UI, not just server logs | UI screen showing full case timeline |
| Public repo | OFFICIAL-10 | "four steps" | P0 | Standard GitHub hygiene per Constitution §19 | Repo audit before freeze |
| 5-min pitch video | OFFICIAL-11 | "four steps" | P0 | Demo must show, not tell (Constitution §20) | Video review against Section 12 thesis |
| Show architecture | OFFICIAL-12 | "four steps" | P0 | Needs one clear diagram in repo/docs and pitch | architecture.md + diagram asset |

---

## 3. Track Direction Comparison

Scored 1–10 per criterion. Criteria: **Money** (measurable recovery), **AI-depth**, **Agentic-depth**, **Demo**, **Eval** (evaluation quality), **Feasibility**, **Diff** (differentiation), **Razorpay-fit**, **Stop** (stopping-rule demonstrability), **Escalate** (compliant-escalation demonstrability), **Audit** (auditability).

| Direction | Money | AI-depth | Agentic | Demo | Eval | Feasibility | Diff | Razorpay-fit | Stop | Escalate | Audit | **Total /110** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A. Payment degradation → root cause → recovery | 8 | 8 | 8 | 8 | 8 | 7 | 6 | 9 | 8 | 7 | 8 | **85** |
| B. Checkout drop-off recovery | 7 | 6 | 6 | 7 | 6 | 8 | 5 | 8 | 6 | 5 | 6 | **70** |
| C. Failed-subscription recovery | 8 | 7 | 7 | 7 | 7 | 6 | 6 | 8 | 7 | 7 | 7 | **77** |
| D. B2B receivables chaser | 9 | 6 | 6 | 6 | 7 | 6 | 6 | 7 | 6 | 8 | 8 | **75** |
| E. Mandate retry sequencer | 7 | 5 | 6 | 5 | 6 | 5 | 5 | 8 | 8 | 6 | 6 | **67** |
| F. Hinglish voice recovery | 6 | 7 | 5 | 9 | 4 | 3 | 9 | 6 | 3 | 4 | 4 | **60** |
| G. Promise-to-pay tracker | 6 | 5 | 5 | 5 | 6 | 6 | 5 | 6 | 5 | 6 | 7 | **62** |

**Reasoning highlights:**

- **A (Payment degradation → root cause → recovery)** scores highest overall. It has the clearest "diagnose then act" narrative, which maps directly onto the official bar's language (detect → diagnose → intervene → recover). Root-cause classification is a genuine ML/reasoning task (not trivial), it naturally produces retryable actions (smart retry timing, alternate payment method nudge, instrument-update prompt) that are easy to bound and measure, and payment failures are Razorpay's most central data object — highest **Razorpay-fit**.
- **D (B2B receivables chaser)** scores highest on raw **Money** (invoices are large, discrete, unambiguous amounts) and **Escalate/Audit** (legal/compliance-style escalation is a natural fit), but weaker on **AI-depth** — reminder sequencing is closer to workflow automation than intelligent diagnosis, unless paired with tone/context-aware reasoning per debtor.
- **F (Hinglish voice)** has the strongest novelty/demo appeal but is the weakest on feasibility, stopping-rule demonstrability, and evaluation quality within buildathon timelines — voice pipelines add integration risk without proportionate judging-criteria payoff, since the bar emphasizes *measured recovery*, not interaction modality.
- **C (Failed-subscription recovery)** is a strong second choice — dunning/retry logic for subscriptions is a well-understood, bounded problem with clean before/after metrics (MRR recovered), but is narrower in scope than A and slightly less differentiated (subscription dunning bots are a known category).

**Recommendation: Direction A — Payment degradation → root cause → recovery action.**

This is not chosen for novelty; it's chosen because it most directly operationalizes the official bar's exact language (detect → diagnose → intervene → recover → measure → escalate → stop → audit) while remaining the most feasible to build with realistic synthetic data in the available time, and it stays closest to Razorpay's actual core product surface (payments), which plausibly matters to evaluators who work there.

**[OUR DESIGN INTERPRETATION]** — Razorpay does not rank or require any direction; this is our judgment call, reversible if you disagree.

---

## 4. Core Product Thesis

- **Product thesis:** A bounded recovery agent that watches a batch of degrading/failed payments, diagnoses *why* each one is failing, chooses the cheapest sufficient intervention, executes it inside hard guardrails, and proves — with numbers, not anecdotes — how much revenue it got back.
- **User value:** A merchant ops/finance user stops manually triaging failed payments and instead sees a queue that's already been diagnosed, acted on, and measured.
- **Business value:** Recovers revenue that would otherwise be silently written off, at a lower cost than blanket retry-everything strategies.
- **AI value:** Root-cause diagnosis and intervention selection genuinely require contextual reasoning (failure code + customer history + amount + timing) that fixed if/else rules handle poorly at the edges.
- **Differentiator:** Every recovered rupee is traceable to a specific diagnosis, a specific policy check, and a specific tool call — nothing is recovered "because the AI said so."

---

## 5. MVP Definition

**MVP must demonstrably show, end to end, on a batch:**

1. **Detection** — ingest a batch of synthetic payment events (mix of successful, degraded/retryable, and terminally failed), and flag which ones represent revenue at risk.
2. **Diagnosis** — for each at-risk payment, classify a root-cause category (e.g., insufficient funds, bank timeout, risk-engine soft decline, expired instrument, network drop) using a rules+LLM hybrid, not pure LLM guessing.
3. **Intervention decision** — map diagnosis + context (amount, customer history, attempt count) to one of a small, fixed set of bounded actions (e.g., immediate retry, delayed retry with backoff window, alternate-method prompt, human/support escalation, no action / write-off).
4. **Bounded execution** — the chosen action is executed through a typed tool interface with policy checks (max attempts, cooldown, eligibility) enforced in code, not by the LLM.
5. **Measured recovery across the batch** — a report showing: revenue at risk (₹), revenue recovered (₹), recovery rate (%), broken down by diagnosis category.
6. **Stopping rules** — demonstrated case where the agent hits max retries / cooldown and stops rather than looping.
7. **Escalation** — demonstrated case where policy routes a case to human escalation instead of automated action (e.g., high-value transaction, repeated failure, suspicious pattern).
8. **Audit trail** — a UI view of one case's full timeline: observation → diagnosis → policy check → action → result → termination reason.

**POST-MVP (explicitly deferred):**

- Multi-channel real notification sending (actual SMS/WhatsApp/email delivery) — POST-MVP; MVP can log "would send X" without a real delivery provider unless time permits.
- Hinglish/voice interaction — POST-MVP, not core to Direction A.
- Live Razorpay test-mode API integration if credentials/setup risk threatens timeline — POST-MVP fallback is a realistic synthetic API-shaped mock, clearly labeled as such.
- Full auth/login system for the dashboard — POST-MVP unless required for demo credibility.
- Model fine-tuning — POST-MVP; MVP uses prompting + structured outputs on a general-purpose LLM.
- A/B testing of intervention strategies — POST-MVP analytics enhancement.

---

## 6. Differentiation (technically credible, demonstrable)

1. **Diagnosis-before-action architecture** — most naive submissions will retry blindly; this one classifies *why* before acting, changing which action is chosen.
2. **Explicit policy engine separate from the LLM** — guardrails are enforced in typed code (max attempts, cooldowns, eligibility, spend/incentive caps), and this separation is visibly demonstrable (e.g., you can show the LLM "wanting" to retry a 6th time and the policy engine blocking it).
3. **Cost-aware intervention selection** — cheapest sufficient action is chosen (e.g., don't escalate to human support for a ₹200 soft decline), which is a real business-logic differentiator over "always retry" or "always escalate" bots.
4. **Batch-level measured outcomes, not single-transaction demos** — recovery rate broken down by diagnosis category, shown as real computed numbers from a reproducible script.
5. **Full per-case audit trail surfaced in the UI**, not just backend logs — a judge can click into any case and see the entire decision chain in plain language.
6. **Adversarial guardrail tests shown live** — deliberately feed a duplicate event, an already-recovered payment, and a max-retry-exceeded case, and show the system correctly refusing to double-act.
7. **Honest false-positive/unnecessary-intervention reporting** — reporting cases where the agent intervened but shouldn't have, rather than only showing wins (mirrors Track 2's "honest metrics" ethos and demonstrates maturity).
8. **Reproducible evaluation harness** — a single script/command that regenerates the batch, reruns the agent, and reproduces the exact recovered-revenue number shown in the demo.

**Explicitly avoided (per Constitution §6/§8):** generic chatbot UI, decorative "multi-agent" framing with no functional separation, unnecessary vector DB/RAG (no unstructured knowledge base is needed for this problem), unnecessary microservice split.

---

## 7. Evaluation Strategy

**[DESIGN ASSUMPTION]** — synthetic data will be used for the batch, since no official dataset has been provided. This assumption stands until Razorpay rules confirm or restrict synthetic data use.

Metrics to compute, all from a reproducible script against a fixed synthetic batch:

- **Revenue at risk (₹)** — sum of flagged-as-risky payment amounts in the batch.
- **Revenue recovered (₹)** — sum of amounts where the intervention led to a synthetic "success" outcome.
- **Recovery rate (%)** — recovered / at-risk.
- **Diagnosis accuracy** — against labeled ground-truth root cause in the synthetic generator (since we control generation, we can know the "true" cause and check the model's classification against it).
- **Intervention correctness** — % of cases where the chosen action matches the policy-defined "correct" action for that diagnosis + context combination.
- **Unnecessary intervention rate** — cases acted on that a stricter policy would have skipped (write-off candidates acted on anyway).
- **Escalation correctness** — % of designed escalation-trigger cases that were actually escalated.
- **Stopping-rule compliance** — % of max-retry/cooldown cases correctly halted.
- **Tool/agent reliability** — success rate of tool calls, malformed-output rate from the LLM, fallback-triggered rate.
- **Audit completeness** — % of cases with a fully populated audit record (no missing required fields).

---

## 8. Data Requirements

**REQUIRED DATA CONCEPTS** (what the model/logic needs, conceptually):

- transaction_id, customer_id, amount, currency
- payment_state (e.g., created, authorized, failed, degraded)
- failure_reason / failure_code
- timestamp(s) — attempt time, degrade time
- attempt_count / retry_history
- payment_instrument type (card, UPI, netbanking, etc.)
- customer_history (past successful payments, past failures, tenure) — for context-aware diagnosis and intervention selection
- risk_flags (e.g., prior chargeback, velocity flags) — optional, for escalation logic

**ACTUAL AVAILABLE DATA:** **[REQUIRES OFFICIAL SOURCE]** — nothing is confirmed. No dataset, schema, or API credential process has been published on the fetched page. Until Razorpay supplies real data or API access, all fields above will be synthesized, and this must be disclosed plainly in the repo/demo (never implied as real production data, per Constitution §6).

---

## 9. Agent Design (conceptual loop)

```
OBSERVE (payment event ingested)
   ↓
CONTEXT (pull customer history, attempt count, amount, instrument)
   ↓
DIAGNOSE (classify root cause)
   ↓
DECIDE (select candidate intervention)
   ↓
POLICY CHECK (guardrail engine: eligible? within limits? not duplicate? not cooled-down?)
   ↓
EXECUTE (typed tool call: retry / prompt-alt-method / escalate / no-action)
   ↓
OBSERVE RESULT (did it succeed, fail, need another cycle?)
   ↓
STOP / RETRY / ESCALATE (per policy)
   ↓
RECORD OUTCOME (audit event, batch metrics update)
```

| Stage | Implementation type | Why |
|---|---|---|
| OBSERVE | Deterministic code | Simple ingestion/parsing, no reasoning needed |
| CONTEXT | Deterministic code (DB query) | Retrieval, not reasoning |
| DIAGNOSE | **LLM (structured output) + rules fallback** | Root-cause classification benefits from contextual reasoning over raw failure codes + history; rules handle unambiguous codes (e.g., explicit "insufficient_funds") without invoking the LLM at all |
| DECIDE | **LLM or lightweight policy-guided model**, constrained to a fixed action set | Needs contextual judgment (amount vs. cost of action), but output space is small and typed |
| POLICY CHECK | **Deterministic code (policy engine)** | Must NOT be LLM-controlled — this is the safety envelope per Constitution §5 |
| EXECUTE | Deterministic typed tool call | Authorization enforced outside the LLM |
| OBSERVE RESULT | Deterministic code | Reading a result status |
| STOP/RETRY/ESCALATE | **Deterministic code**, informed by policy thresholds | Must be auditable and non-bypassable |
| RECORD OUTCOME | Deterministic code | Structured logging |

**Explicit non-agentification:** arithmetic (₹ sums, rate %), retry-count checks, and cooldown-window math are NOT sent through the LLM — plain code, per Constitution §4.

---

## 10. Guardrails

**[DESIGN PROPOSAL]** — none of these are Razorpay-mandated; they are our engineering choices to satisfy the "bounded" and "compliant escalation"/"stopping rules" bar.

- Maximum retry attempts per transaction (e.g., 3), enforced in the policy engine regardless of what the LLM recommends.
- Cooldown period between retry attempts (e.g., exponential backoff window).
- Transaction eligibility rules (e.g., don't auto-retry a payment already refunded, already disputed, or already fully failed terminally).
- Escalation thresholds (e.g., transaction amount above ₹X, or attempt_count exceeded → auto-route to human/escalation queue instead of further automated action).
- Duplicate-event prevention / idempotency (same transaction_id + event should not trigger two competing actions).
- Action authorization enforced outside the LLM (the policy engine, not the LLM, has final say on whether an action executes).
- Explicit success termination (mark case "recovered" and stop) and failure termination (mark case "unrecoverable" and stop) states, so the agent doesn't loop indefinitely.

---

## 11. Audit Trail Schema

Per case, record (structured, queryable, no hidden chain-of-thought):

```
case_id, transaction_id, timestamp
risk_assessment: { flagged: bool, reason_summary }
diagnosis: { category, concise_explanation }
decision: { chosen_action, concise_rationale }
policy_check: { approved: bool, rule_triggered_if_denied }
tool_invocation: { tool_name, parameters }
tool_result: { status, detail }
outcome: { recovered: bool, amount }
escalation: { triggered: bool, reason }
termination_reason: { success | max_retries | cooldown_active | ineligible | escalated }
```

Example of the kind of concise explanation that should appear in the UI (per Constitution §11):
"Classified as a bank-timeout failure; retry permitted because attempt count (1) is below the policy limit (3)."

---

## 12. 5-Minute Demo Thesis (not the final script — just the shape)

1. Problem: revenue silently leaks through failed/degrading payments.
2. Show a batch loading — revenue at risk total appears.
3. Click into one case: AI diagnoses root cause live.
4. Show intervention decision + policy check passing.
5. Show the action executing and succeeding — money recovered ticks up.
6. Show a second case where the policy engine blocks a 4th retry attempt (stopping rule, visibly).
7. Show a third case escalated to a human queue (compliant escalation, visibly).
8. Cut to the batch-level dashboard: recovery rate, ₹ recovered, breakdown by cause.
9. Cut to the audit trail for one case, read the plain-English decision trail aloud.
10. Close on the architecture diagram, 10 seconds, showing the guardrail layer explicitly.

---

## 13. Architecture Options

### Option 1 — Modular Monolith (Recommended)

- **Components:** FastAPI backend (single service) with clearly separated internal modules: `ingestion`, `diagnosis`, `policy_engine`, `tools`, `audit`. PostgreSQL for transactions/cases/audit events. React/Next.js frontend consuming REST APIs. LLM calls abstracted behind a `ModelProvider` interface (swappable).
- **Data flow:** Batch generator → ingestion API → diagnosis (LLM+rules) → policy engine → tool execution → outcome → Postgres → dashboard queries Postgres.
- **AI flow:** Structured-output LLM calls for diagnosis and candidate-action selection; deterministic policy engine has veto power.
- **Strengths:** Fastest to build, easiest to test end-to-end, easiest to explain in a 5-minute video, lowest infra risk, matches Constitution §8's stated preference.
- **Weaknesses:** Less "impressive-sounding" architecture; scaling story is weaker (not a real concern for a buildathon).
- **Complexity:** Low-medium. **Demo complexity:** Low. **Scalability:** Adequate for buildathon scope, not production-scale. **Eval quality:** High (everything is inspectable in one codebase). **Risks:** Low.

### Option 2 — Event-Driven Pipeline

- **Components:** Same modules, but connected via an event queue (e.g., Redis Streams or a simple in-process event bus) so each stage (ingest → diagnose → decide → execute → record) is a discrete event-consumer, enabling replay and clearer observability boundaries.
- **Strengths:** Very clean audit-trail story (every stage is literally an event), naturally supports "batch" processing framing, good demonstration of "observability" from Constitution §11.
- **Weaknesses:** Added infra complexity (queue setup, consumer lifecycle) for a benefit (replay/observability) that a well-designed Postgres audit table mostly achieves anyway at this scale.
- **Complexity:** Medium-high. **Demo complexity:** Medium. **Scalability:** Good. **Eval quality:** High. **Risks:** Medium — more moving parts to debug under time pressure, higher chance of a demo-day infra failure.

### Option 3 — Notebook/Batch-Script-First, Thin UI Later

- **Components:** Core agent loop and policy engine built and validated first as a well-tested Python package/CLI script operating on a batch CSV/DB, with a thin FastAPI+React layer added only afterward to visualize existing results.
- **Strengths:** De-risks the hardest part (does the diagnosis+policy logic actually work and produce believable numbers?) before spending time on UI polish; very reproducible ("run this one command to regenerate the exact numbers").
- **Weaknesses:** Risk of the UI feeling bolted-on or under-baked if time runs out, which hurts "demo strength" and "visually polished" criteria from the Constitution.
- **Complexity:** Low (core), Medium (if UI added late under time pressure). **Demo complexity:** Depends heavily on whether UI phase gets enough time. **Scalability:** N/A at this scope. **Eval quality:** Highest of the three (logic-first, most testable). **Risks:** Medium — timeline risk shifts to the back half of the project.

### Recommendation: **Option 1 — Modular Monolith**

It satisfies every explicit and implied requirement (bounded execution, batch measurement, escalation, stopping rules, audit trail) with the lowest implementation and demo risk, matches the Constitution's stated default stack and "avoid unnecessary microservices" principle, and leaves the most schedule slack for the parts that actually differentiate the submission (diagnosis quality, guardrail tests, honest evaluation, demo polish) rather than infrastructure plumbing.

---

## 14. Recommended Execution Plan

| Phase | Goal | Inputs | Outputs | Verification | Done Criteria |
|---|---|---|---|---|---|
| 0 | Challenge ingestion | Official page | This analysis exists | Cross-checked against live fetch | ✅ Complete |
| 1 | Requirements | Phase 0 output | This document | You approve/amend | Awaiting your sign-off |
| 2 | Product spec | Approved Phase 1 | One-pager: thesis, MVP, personas | Reviewed by you | Approved before Phase 3 |
| 3 | Architecture | Phase 2 | Chosen architecture doc, diagram | Reviewed by you | Approved before any code |
| 4 | Data design | Phase 3 | Synthetic data generator spec + schema | Sample batch inspected manually | Schema + generator agreed |
| 5 | Backend foundation | Phase 4 | FastAPI skeleton, DB models, migrations | Runs locally, health check passes | CRUD on core entities works |
| 6 | AI/agent layer | Phase 5 | Diagnosis + decision modules | Unit tests on structured outputs | Correct classification on labeled synthetic set |
| 7 | Guardrails | Phase 6 | Policy engine module | Adversarial tests (Section 16 of Constitution) | All guardrail tests pass |
| 8 | Frontend | Phase 7 (APIs stable) | Dashboard screens | Manual UX pass, loading/error states checked | Real data renders correctly, no fake buttons |
| 9 | Integration | Phase 8 | End-to-end working app | Full batch run through UI | One complete case traceable start to finish |
| 10 | Evaluation | Phase 9 | Metrics report, reproducible script | Rerun script, confirm same numbers | Numbers match repo claims |
| 11 | Testing | Phase 10 | Full test suite | CI run or manual full pass | All test categories from Constitution §16 covered |
| 12 | Security | Phase 11 | Secret scan, input validation review | grep for secrets, review auth boundaries | Clean scan, no committed secrets |
| 13 | Demo engineering | Phase 12 | Script + recording | Watch full run-through | Fits 5 minutes, shows working product |
| 14 | Documentation | Phase 13 | README, architecture.md, evaluation.md, etc. | Fresh-eyes read-through | A stranger could run it from README alone |
| 15 | Final audit | Phase 14 | Full checklist from Constitution §21 | Walk every audit item | All critical checks pass |
| 16 | Submission freeze | Phase 15 | Frozen repo + video + form | Final diff review | Submitted, nothing changes after |

---

## 15. Technology Strategy

Minimal stack, justified against Direction A's actual needs (not popularity):

- **Backend:** Python + FastAPI — matches Constitution default, good typed-model support (Pydantic) for structured LLM outputs and policy validation.
- **Database:** PostgreSQL — relational fits transaction/case/audit-event data well; no graph or vector data needed for this direction, so no vector DB.
- **AI:** Provider-abstracted structured-output calls (e.g., Claude via Anthropic API) — no fine-tuning needed for MVP; abstraction layer allows provider swap without rewriting business logic.
- **Frontend:** React + Next.js + TypeScript, a mature charting library (e.g., Recharts) for the batch metrics views.
- **Auth:** Skip unless demo credibility requires it — POST-MVP.
- **Deployment:** Local + a simple one-command reproducible run is sufficient for a buildathon; live hosting is a nice-to-have, not required by anything on the official page. **[REQUIRES OFFICIAL SOURCE]** if this changes.
- **Dev tooling:** Claude Code for implementation, CodeRabbit for review, GSD-style phase discipline as already defined in the Constitution — these remain accelerators; the repo must stand on its own without requiring an evaluator to trust the tools used to build it.

---

## 16. Final Output Summary

**A. Recommended Track 3 direction:** A — Payment degradation → root cause → recovery action.

**B. Why:** It most directly implements the official bar's exact sequence (detect → diagnose → intervene → recover → measure → escalate → stop → audit), is the most feasible to build convincingly with synthetic data in buildathon timelines, and stays closest to Razorpay's core payments surface.

**C. MVP:** Batch ingestion → root-cause diagnosis → bounded intervention selection → policy-gated execution → batch-level recovery metrics → at least one demonstrated stopping-rule case and one escalation case → full per-case audit trail in the UI. (Full detail in Section 5.)

**D. Top 5 differentiators:**
1. Diagnosis-before-action (not blind retry).
2. Policy engine with real veto power over the LLM, demonstrated live.
3. Cost-aware intervention selection (cheapest sufficient action).
4. Batch-level, reproducible, honestly-reported metrics (including false positives).
5. Full plain-language audit trail surfaced in the UI, not buried in logs.

**E. Top 5 risks:**
1. No real dataset/API access confirmed — synthetic data quality becomes the whole credibility question.
2. Scope creep into all three sub-domains (failures + abandonment + receivables) diluting depth — mitigated by committing to Direction A only for MVP.
3. LLM output reliability (malformed structured outputs) breaking the pipeline — mitigated by rules fallback + validation.
4. Demo time pressure causing guardrail/audit-trail screens to be cut — mitigated by Phase 13 being a dedicated phase, not an afterthought.
5. Unknown judging weights mean we're optimizing against inferred priorities, not confirmed ones — mitigated by weighting toward the literal bar language, which is the only real ground truth available.

**F/G. Architectures:** Three proposed in Section 13; **Option 1 (Modular Monolith) recommended.**

**H. What I still need from you:**
1. Confirmation of Direction A (or override with a different direction).
2. Any additional official material if it exists (dataset, API docs, deadline, judging rubric, team rules) — even informal screenshots/emails from Razorpay count as more authoritative than my inference.
3. Solo or team submission?
4. Rough timeline you're working against (even an estimate helps sequence phases realistically).

**I. Exact next step:** Once you confirm the direction and answer the above, I'll produce the **Phase 2 Product Specification** (personas, exact screen list, exact synthetic data generator design, exact intervention/action taxonomy) — still no code, per the gate rule.
