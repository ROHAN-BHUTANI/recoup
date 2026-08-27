# Razorpay AI Buildathon — Track 3 (AI Revenue Recovery)
## Phase 2: Complete Product Specification

**Source hierarchy in force for this document:**
L1 Official Razorpay material → L2 Approved Phase 1 analysis → L3 Verified technical documentation → L4 Explicit design decisions → L5 Engineering assumptions.
Approved direction: **A — Payment degradation → root cause → recovery action.** Approved architecture: **Option 1 — Modular Monolith.** Neither is reopened here. No application code is written in this document. No repository is initialized.

---

## A. Product Name Candidates

| # | Name | Note |
|---|---|---|
| 1 | **Recoup** | Plain English word meaning "regain money lost" — exact semantic fit |
| 2 | Reclaim | Strong, slightly more generic (used broadly across industries) |
| 3 | Ledgerline | Evokes accounting/finance precision |
| 4 | Repay Loop | Descriptive but a little mechanical |
| 5 | Continuum Pay | Evokes closing the loop, but abstract |
| 6 | Salvage | Strong meaning, slightly negative connotation ("salvage" implies wreckage) |
| 7 | Root & Recover | Directly names the two-step thesis (diagnose root cause, then recover) but long for a product name |
| 8 | Winback Engine | Clear but sounds like a marketing tool, not payments |
| 9 | Restitch | Wordplay with "Stitch" (UI tool) — cute but risks confusion with the design tool itself |
| 10 | Revenant | "One who returns" — clever metaphor for recovered revenue, but too abstract for a judge skimming a repo in 5 minutes |

## B. Final Recommended Name: **Recoup**

One word, immediately legible to a non-technical judge, directly names the outcome the product is judged on ("measured money recovered"), no naming collision with anything in the Razorpay product family that I'm aware of **[UNVERIFIED — a trademark/name-clash check was not performed and is out of scope for this assistant]**.

## C. One-Line Product Thesis

Recoup is a bounded AI agent that diagnoses why a payment is failing, chooses the cheapest sufficient way to win it back, and proves — with audited, reproducible numbers — how much revenue it actually recovered.

## D. Problem Statement

Payments degrade and fail for many distinct reasons — insufficient funds, bank timeouts, expired instruments, soft risk declines, network drops — and most merchants respond with one blunt strategy: retry everything the same way, or do nothing. Blind retry-everything wastes cost and annoys customers on unrecoverable transactions; doing nothing abandons money that was genuinely recoverable. The gap is a system that tells the difference, acts differently depending on the diagnosis, and can prove afterward that the differentiated approach actually recovered more money than a naive baseline — while staying inside hard limits so it never retries forever, never double-charges, and always produces a trail a human can inspect.

## E. User Personas

| Persona | Role | Goals | Pain today |
|---|---|---|---|
| **Meera** | Merchant Finance/Ops Lead | Wants to see total revenue at risk, how much was recovered this batch/period, and which failure categories cost the most | Manually exports failed-payment CSVs and guesses which ones are worth chasing |
| **Farhan** | Support/Escalation Specialist | Handles the subset of cases the system can't safely automate (high value, repeated failure, ambiguous) | Currently gets failed payments dumped on him with no diagnosis or history attached |
| **Priya** *(secondary, evaluator lens)* | Technical judge / hiring panel | Needs to verify, in 5 minutes, that recovered-revenue numbers are real, reproducible, and the system is actually bounded | Most buildathon submissions can't survive "show me you didn't just hardcode the demo" |

## F. User Journeys

1. **Daily triage (Meera):** Opens Executive Overview → sees revenue-at-risk total and recovery rate for the current batch → drills into Revenue-at-Risk Queue → opens one case → reads the plain-language diagnosis and decision → sees outcome.
2. **Escalation handling (Farhan):** Opens Escalation Queue → sees a case flagged with reason ("amount exceeds auto-recovery threshold") → reviews the same audit trail Meera would see → manually resolves and records outcome outside the automated loop.
3. **Batch evaluation (Priya / any evaluator):** Runs the single reproducible evaluation command from the README → gets the exact same recovery-rate, diagnosis-accuracy, and baseline-comparison numbers shown in the demo video → optionally opens the Batch Evaluation screen to see the same numbers rendered.
4. **Policy configuration (POST-MVP, admin persona):** Adjusts a guardrail threshold (e.g., max retry count) → reruns the batch → observes how outcomes shift — deferred past MVP per Phase 1.

## G. Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | System ingests a batch of payment events (synthetic, see Section S) |
| FR-02 | System flags which events represent revenue at risk vs. healthy/already-terminal |
| FR-03 | System diagnoses a root-cause category for each at-risk event |
| FR-04 | System proposes an intervention from a fixed, typed action taxonomy (Section P) |
| FR-05 | System validates every proposed intervention against a deterministic policy engine before execution |
| FR-06 | System executes approved interventions through typed tools only |
| FR-07 | System records an outcome for every executed intervention |
| FR-08 | System advances each case through an explicit state machine (Section Q) with enforced terminal states |
| FR-09 | System computes and displays batch-level metrics: revenue at risk, revenue recovered, recovery rate, breakdown by diagnosis category |
| FR-10 | System produces a full audit trail per case, viewable in the UI |
| FR-11 | System demonstrates at least one stopping-rule case (max retries/cooldown reached) |
| FR-12 | System demonstrates at least one compliant-escalation case |
| FR-13 | System prevents duplicate actions on the same transaction/event (idempotency) |
| FR-14 | System compares its recovery performance against at least one deterministic baseline strategy on the same batch |
| FR-15 | Every number shown in the UI is queryable back to a database record — nothing is hardcoded display text |

## H. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | Full batch run and evaluation must be reproducible from a single documented command, with a fixed random seed |
| NFR-02 | No secrets/credentials committed to the repository |
| NFR-03 | The LLM has no direct execution authority — every action passes through the deterministic policy engine (Constitution §5) |
| NFR-04 | UI must have real loading, error, and empty states — no screen may silently show fabricated data |
| NFR-05 | Audit trail must never expose raw model chain-of-thought — only concise, human-readable decision explanations |
| NFR-06 | System should run fully on a local machine without external paid infrastructure beyond the LLM API |
| NFR-07 | Latency target: a single case (diagnosis → policy → execution) completes in well under demo-relevant time (a few seconds), soft target only — **[DESIGN ASSUMPTION]**, no official latency requirement exists |
| NFR-08 | Codebase must pass the adversarial guardrail test suite (Section AC) before the repository is considered demo-ready |

## I. MVP (restated and finalized from Phase 1, Section 5)

Detection → diagnosis → bounded intervention selection → policy-gated execution → batch-level recovery metrics → ≥1 stopping-rule case → ≥1 escalation case → full per-case audit trail in UI → baseline comparison (new, elevated from "nice to have" to MVP because Section 14 of your Phase 2 brief makes it explicit: "we need to prove why the AI system is better than a simple rule").

## J. Post-MVP

- Real notification delivery (SMS/WhatsApp/email) — MVP logs "would notify X" only
- Hinglish/voice interaction
- Live Razorpay test-mode API integration (fallback: clearly-labeled synthetic API-shaped mock)
- Authentication/login system
- Model fine-tuning
- Policy Configuration admin screen
- A/B testing of intervention strategies
- Real-time streaming ingestion (MVP processes discrete batches)

## K. Agent Capabilities (LLM-driven, structured output only)

- Root-cause diagnosis of ambiguous/context-dependent failures (where the raw failure code alone is insufficient — e.g., distinguishing a genuinely terminal soft-decline from a transient one given customer history)
- Proposing one intervention from the fixed taxonomy, with a concise rationale
- Producing the human-readable audit explanation text for its own diagnosis/decision (not its raw reasoning — a distilled summary)

## L. Deterministic Capabilities (code, not LLM)

- Ingestion and parsing of payment events
- Context retrieval (customer history, attempt count, amount)
- Rules-based diagnosis for unambiguous failure codes (e.g., an explicit `insufficient_funds` code needs no LLM call at all — this also reduces cost and malformed-output risk)
- Policy engine: eligibility, retry limits, cooldowns, idempotency, amount thresholds, escalation triggers
- Tool execution and result handling
- State machine transitions
- All arithmetic: sums, rates, percentages, batch metrics
- Audit event logging

## M. Tool Definitions

All tools are typed functions the policy engine authorizes before invocation. The LLM can only *propose* which tool it thinks is appropriate; it never calls a tool directly.

| Tool | Signature (conceptual) | Precondition (checked by policy engine) | Effect |
|---|---|---|---|
| `RetryPaymentTool` | `(transaction_id, attempt_number)` | attempt_number ≤ max_retries; cooldown elapsed since last attempt; case not already terminal | Simulates a retry attempt; returns success/fail per synthetic ground truth |
| `PromptAlternateMethodTool` | `(transaction_id, customer_id)` | diagnosis indicates instrument-level failure (e.g., expired card); not already prompted this case | Logs a simulated prompt event; may or may not lead to recovery per synthetic model |
| `NotifyCustomerTool` | `(customer_id, template_id)` | case eligible for customer contact; contact-frequency cap not exceeded | Logs a simulated notification (POST-MVP: real delivery) |
| `EscalateToSupportTool` | `(case_id, reason)` | escalation trigger condition met (amount threshold, repeated failure, ambiguous diagnosis, malformed AI output) | Creates an `escalations` record; case moves to `ESCALATED` |
| `NoActionTool` | `(case_id, reason)` | diagnosis indicates terminal/unrecoverable, or cost of any action exceeds expected benefit | Marks case `WRITTEN_OFF`; no further action possible |

## N. Policy Engine

First-class deterministic module. It is the only component with authority to approve an action.

**Responsibilities:**
- Eligibility checks (has the transaction already been refunded, disputed, or reached a terminal state?)
- Retry limits (`max_retries`, illustrative default = 3 — **[DESIGN PROPOSAL]**)
- Cooldowns (exponential backoff between attempts — illustrative: 1st retry immediate, 2nd after 30 min, 3rd after 4 hrs — **[DESIGN PROPOSAL]**, tunable)
- Idempotency (keyed on `transaction_id` + `event_id`; a duplicate event cannot spawn a second concurrent action)
- Already-recovered handling (a case in `RECOVERED` state rejects any further proposed action)
- Amount thresholds (illustrative: amount > ₹5,000 soft-declines auto-escalate rather than auto-retry — **[DESIGN PROPOSAL]**, value is illustrative, not derived from any official source)
- Malformed/unsafe AI output handling (schema validation failure → fall back to rules-only decision or auto-escalate, never silently retry with guessed parameters)
- Tool failure / timeout handling (treated as a retryable system fault, subject to its own separate retry cap distinct from the business-level retry cap, to avoid conflating "payment failed" with "our tool call failed")
- State consistency (rejects any transition not explicitly allowed by the state machine in Section Q)

**Example policy decisions (illustrative):**

```
Case A: attempt_number=2, max_retries=3, cooldown_elapsed=true, amount=₹850
→ APPROVE RetryPaymentTool

Case B: attempt_number=4, max_retries=3
→ REJECT → reason: "retry_limit_exceeded" → transition to STOPPED

Case C: diagnosis="soft_decline", amount=₹7,200 (> ₹5,000 threshold)
→ REJECT proposed RetryPaymentTool → reason: "amount_exceeds_auto_threshold" → transition to ESCALATED

Case D: duplicate event_id received for a case already in RECOVERED state
→ REJECT → reason: "already_recovered" → no new audit action, logged as ignored-duplicate
```

## O. Guardrails

**[DESIGN PROPOSAL]** throughout this section — none are Razorpay-mandated.

- Max retry attempts per transaction (illustrative default: 3)
- Cooldown/backoff window between attempts
- Eligibility rules (no action on refunded/disputed/already-terminal transactions)
- Amount-based escalation threshold
- Duplicate-event / idempotency protection
- Action authorization enforced by the policy engine, never by the LLM
- Explicit success termination (`RECOVERED`) and failure termination (`STOPPED`, `WRITTEN_OFF`) states so no case loops indefinitely
- Malformed AI output never executes — always falls back or escalates

## P. Intervention Taxonomy

| Action | Eligibility | Prerequisite | Cost | Risk | Expected benefit | Stopping condition | Escalation condition |
|---|---|---|---|---|---|---|---|
| **Immediate retry** | Transient failure diagnosis (network drop, bank timeout) | attempt_number = 1 | Low | Low (minor customer friction if it fails again) | High for genuinely transient causes | Success → RECOVERED; failure → re-diagnose or next attempt | N/A |
| **Delayed retry (backoff)** | Diagnosis suggests time-dependent recovery (e.g., insufficient funds likely to resolve on payday) | attempt_number ≤ max_retries, cooldown elapsed | Low | Low | Medium | Success → RECOVERED; limit reached → STOPPED | N/A |
| **Alternate payment-method prompt** | Diagnosis is instrument-level (expired card, unsupported method) | Not already prompted this case | Medium (customer friction) | Medium | Medium-high | Customer responds (success) or ignores (→ STOPPED after timeout) | N/A |
| **Customer notification** | Any recoverable diagnosis where a nudge could help | Contact-frequency cap not exceeded | Low | Low (spam risk) | Low-medium, supportive of other actions | N/A (supporting action, not terminal) | N/A |
| **Support escalation** | Amount above threshold, repeated failure, ambiguous/malformed diagnosis | None (this is the safety-valve action) | Medium (human time cost) | Low (safest action) | Variable (depends on human follow-up) | Human resolves → RECOVERED or WRITTEN_OFF | This *is* the escalation |
| **No action / terminal write-off** | Diagnosis indicates unrecoverable (fraud-flagged, hard decline, expired opportunity window) | None | None | None | None (explicitly gives up) | Immediate → WRITTEN_OFF | N/A |

The LLM selects only from this fixed set — it cannot invent a new action; the structured-output schema's `action` field is a closed enum, and any value outside it is treated as malformed output (Section N).

## Q. Recovery Lifecycle (State Machine)

```
NEW
  → RISK_DETECTED               [entry: event flagged at-risk by detection stage]
      → DIAGNOSING              [entry: context retrieved]
          → INTERVENTION_PROPOSED   [entry: LLM/rules propose one action]
              → POLICY_CHECK
                  ├── REJECT →  ESCALATED   [reason: amount/ambiguity/malformed output]
                  ├── REJECT →  STOPPED     [reason: retry_limit_exceeded / ineligible]
                  └── APPROVE → EXECUTING
                                  → OUTCOME_RECEIVED
                                      ├── SUCCESS      → RECOVERED   [terminal]
                                      ├── RETRYABLE    → DIAGNOSING  [loop, attempt_number+1]
                                      ├── LIMIT_REACHED→ STOPPED     [terminal]
                                      └── HUMAN_REQUIRED → ESCALATED [terminal from agent's perspective]
ESCALATED → RECOVERED | WRITTEN_OFF   [terminal, resolved by human, outside agent loop]
```

**Terminal states:** `RECOVERED`, `STOPPED`, `WRITTEN_OFF`, and `ESCALATED`-then-resolved.
**Forbidden transitions (enforced by policy engine, not the LLM):** any direct jump from `NEW` to `EXECUTING`; any transition out of a terminal state; any repeated `EXECUTING` without passing back through `POLICY_CHECK`.
**Every state transition emits an audit event** (Section V).

This differs from the illustrative example in your prompt in one respect: `ESCALATED` is modeled as reachable both from a policy rejection *and* from a `HUMAN_REQUIRED` outcome signal, since both are legitimate escalation triggers in Direction A (ambiguous diagnosis before execution, and unresolved outcome after execution).

## R. Data Model

| Entity | Purpose | Key fields | Relationships | Indexes/Constraints | Lifecycle |
|---|---|---|---|---|---|
| `customers` | Identity + history for context | id, name, tenure_days, past_failure_count | 1—N `payments` | PK id | Static per batch |
| `payments` | The underlying payment record | id, customer_id, amount, currency, instrument_type, created_at | N—1 `customers`; 1—N `payment_attempts` | FK customer_id | Created once, read-mostly |
| `payment_attempts` | Each individual attempt (original + retries) | id, payment_id, attempt_number, status, failure_code, timestamp | N—1 `payments` | FK payment_id; unique (payment_id, attempt_number) | Appended per attempt |
| `failure_events` | Raw ingested failure signal | id, payment_attempt_id, raw_reason, timestamp | 1—1 `payment_attempts` | FK payment_attempt_id | Immutable once ingested |
| `recovery_cases` | The case being tracked through the state machine | id, payment_id, state, attempt_number, created_at, updated_at | 1—1 `payments` (per active recovery cycle); 1—N `diagnoses`, `interventions`, `policy_decisions`, `audit_events` | FK payment_id; state ∈ enum | Follows state machine (Section Q) |
| `diagnoses` | Root-cause classification per attempt | id, recovery_case_id, category, confidence, rationale_summary, source (`llm`\|`rules`) | N—1 `recovery_cases` | FK recovery_case_id | Append-only, one per diagnosis cycle |
| `interventions` | Proposed action before policy check | id, recovery_case_id, action, rationale_summary | N—1 `recovery_cases` | FK; action ∈ closed enum (Section P) | Append-only |
| `policy_decisions` | Result of policy engine evaluation | id, intervention_id, approved (bool), reason | 1—1 `interventions` | FK intervention_id | Immutable once written |
| `tool_executions` | Record of actual tool invocation | id, policy_decision_id, tool_name, parameters, result_status | 1—1 `policy_decisions` (only for approved) | FK policy_decision_id | Immutable |
| `recovery_outcomes` | Final result of an executed intervention | id, recovery_case_id, recovered (bool), amount, timestamp | N—1 `recovery_cases` | FK recovery_case_id | One per execution cycle |
| `escalations` | Escalation record | id, recovery_case_id, reason, resolved_by, resolution, resolved_at | 1—1 `recovery_cases` (when escalated) | FK recovery_case_id | Created on escalation, updated on human resolution |
| `audit_events` | Full append-only trail | id, recovery_case_id, event_type, payload_summary, timestamp | N—1 `recovery_cases` | FK recovery_case_id; append-only, never updated/deleted | Grows monotonically |
| `batch_runs` | One reproducible batch execution | id, seed, started_at, completed_at, case_count | 1—N `recovery_cases` (via batch_id FK on cases) | PK id | One per evaluation run |
| `metrics` | Computed batch-level aggregates | id, batch_run_id, revenue_at_risk, revenue_recovered, recovery_rate, breakdown_json | 1—1 `batch_runs` | FK batch_run_id | Computed after batch completes, never hand-edited |

No tables beyond this set are currently justified; a `notifications` table is deferred to POST-MVP alongside real delivery.

## S. Synthetic Data Strategy — **[DESIGN ASSUMPTION]**

No official Track 3 dataset exists; this entire section is our design choice, adopted because no dataset has been supplied and none is expected without further official material.

**Generator requirements:**
- Fixed random seed for full reproducibility (documented in README, e.g., `seed=42`)
- Mix of case types, deliberately including hard/adversarial ones:
  - Recoverable transient failures (network drop, bank timeout)
  - Recoverable but instrument-level (expired card → needs alt-method prompt, not retry)
  - Terminal failures (fraud-flagged, hard decline) — must NOT be recovered by design
  - Repeated failures (tests retry-limit and stopping rules)
  - High-value soft declines (tests amount-threshold escalation)
  - Ambiguous cases where the "correct" action is genuinely borderline (tests diagnosis quality honestly, not just easy wins)
  - Duplicate events (tests idempotency)
  - Already-resolved-elsewhere cases (tests already-recovered handling)
- **Ground truth preserved separately** from what the agent sees: the generator knows the "true" underlying cause and the "true" recoverability, but the agent only sees the same surface signals a real system would (failure code, amount, history) — this is what makes diagnosis accuracy measurable without circularity **[note: this directly addresses the label-circularity failure mode flagged as a risk in prior related research work — a lesson explicitly carried over]**
- Controlled noise: some fraction of surface signals are intentionally misleading (e.g., a failure code that looks transient but is actually terminal) so the system isn't graded on an artificially easy dataset

**Pipeline stages, kept separate:**
1. `generate` — produces raw payment/attempt/failure records + hidden ground truth (not shown to the agent)
2. `ground_truth` — stored separately, used only by the evaluation stage
3. `agent_evaluation` — runs the actual agent pipeline against the generated batch (agent never sees ground truth)
4. `reporting` — compares agent decisions/outcomes against ground truth and against baseline strategies, produces the metrics in Section T

## T. Evaluation Methodology

Computed by the reproducible `reporting` stage against the fixed-seed batch:

| Metric | Definition |
|---|---|
| Detection quality | % of truly at-risk payments correctly flagged as at-risk |
| Diagnosis accuracy | % match between predicted root-cause category and generator ground truth |
| Intervention quality | % of cases where chosen action matches the policy-optimal action for that diagnosis+context |
| Revenue recovered (₹) | Sum of amounts where the simulated outcome is success |
| Recovery rate (%) | Recovered ÷ at-risk |
| Unnecessary-intervention rate | % of acted-on cases that should have been left alone (ground truth = unrecoverable) |
| Escalation accuracy | % of designed escalation-trigger cases actually escalated |
| Stopping-rule compliance | % of max-retry/cooldown cases correctly halted, zero tolerance for violations |
| Tool/agent reliability | Tool-call success rate; malformed-LLM-output rate; fallback-triggered rate |
| Audit completeness | % of cases with a fully populated, no-missing-field audit record |

**Baselines (Section 14 requirement — "why is the AI system better than a simple rule"):**

| Baseline | Description |
|---|---|
| Retry-everything | Every at-risk case gets immediate retry, no diagnosis, no cap beyond a single fixed global retry count |
| Fixed-schedule retry | Every at-risk case retried on the same fixed backoff schedule regardless of diagnosis |
| Rules-only (no LLM) | Diagnosis and action selection done entirely by hand-written rules, no LLM call at all |

Recoup's hybrid (rules for unambiguous cases + LLM for ambiguous/contextual cases, both gated by the same policy engine) is compared against all three baselines on the *identical* batch, same seed, same policy engine — isolating the actual value the diagnosis-then-differentiated-action approach adds, rather than comparing against a strawman.

## U. Batch Simulation Design

- One `batch_run` = one seeded synthetic generation + one full agent pass + one evaluation pass, producing one `metrics` row.
- The same batch is also run through each baseline strategy (Section T) for comparison, recorded as additional `batch_runs` tagged by strategy, so the metrics table itself proves the comparison rather than a claim in prose.
- The demo and the repository must use the exact same seed/command so a judge can reproduce the same recovered-revenue figure independently.

## V. Audit Trail (finalized schema)

Extends Phase 1 Section 11 with explicit source table mapping:

```
audit_events row =
  recovery_case_id, event_type ∈ {
    RISK_DETECTED, DIAGNOSIS_MADE, INTERVENTION_PROPOSED,
    POLICY_APPROVED, POLICY_REJECTED, TOOL_INVOKED, TOOL_RESULT,
    OUTCOME_RECORDED, ESCALATED, STATE_TRANSITION
  },
  payload_summary (concise, human-readable — e.g.
    "Classified as bank-timeout failure; retry approved, attempt 1 of 3"),
  timestamp
```
No raw model chain-of-thought is ever stored or shown — only the distilled `rationale_summary` fields already defined on `diagnoses` and `interventions` (Section R), consistent with Constitution §11 and NFR-05.

## W. Frontend Information Architecture

**Screens finalized for MVP** (from the 9 candidates, cut to what the demo and judges actually need — Policy Configuration and a separate standalone "Agent Activity" screen are folded into Case Detail/Overview to avoid screen bloat that adds demo time without adding proof):

| Screen | Purpose | Primary user | Key metrics/data | MVP? |
|---|---|---|---|---|
| **1. Executive Overview** | Batch-level snapshot | Meera | Revenue at risk, revenue recovered, recovery rate, breakdown by cause, baseline comparison | MVP |
| **2. Revenue-at-Risk Queue** | List of active cases | Meera | Case list with state, amount, diagnosis, age | MVP |
| **3. Recovery Case Detail** | Full audit trail for one case | Meera / Farhan | Full state-by-state timeline, diagnosis, decision, policy check, outcome | MVP |
| **4. Escalation Queue** | Cases needing human action | Farhan | Escalated cases, reason, resolve action | MVP |
| **5. Batch Evaluation** | Reproducibility + baseline comparison view | Priya (evaluator) | The exact Section T metrics table, rendered | MVP |
| **6. Policy/System Configuration** | Adjust guardrail thresholds | Admin | Threshold values | POST-MVP |

For every MVP screen — purpose/primary user/key metrics already tabulated above; remaining required detail:

- **Loading state:** skeleton cards/table rows, never a blank screen
- **Empty state:** "No cases in this batch yet — run a batch to populate this view" with a visible command hint, not a silent blank
- **Error state:** explicit error banner naming which API call failed, never a silently-stale number
- **Success state:** real numbers rendered from the API response, no placeholder values ever shipped
- **Responsive behavior:** two-column card grid collapsing to single column below ~768px; tables become horizontally scrollable rather than truncating financial data

**Stitch prompts** (visual generation only — output will be adapted into the actual codebase per Constitution §9, never screenshot-pasted):

> **Executive Overview:** "Fintech-grade analytics dashboard, dark ink palette with a single confident accent color for currency figures, dense but uncluttered information hierarchy. Top row: three large stat cards — Revenue at Risk, Revenue Recovered, Recovery Rate — each with a small trend indicator. Below: a horizontal bar chart breaking recovered revenue down by root-cause category. Below that: a compact comparison table showing our system vs. two baseline strategies on the same batch. Typography: a clean grotesk sans for numbers, slightly condensed for labels. No decorative illustrations, no fake chat bubbles, no meaningless icons — every element maps to a real number."

> **Revenue-at-Risk Queue:** "Dense data table, one row per case: amount, diagnosis category (colored status pill), current state (colored status pill: risk-detected/diagnosing/proposed/executing/recovered/stopped/escalated), age. Sortable columns, subtle row hover, click-through to case detail. A small filter bar above by state and diagnosis category. Empty state shows a centered muted illustration-free message with the exact CLI command to populate a batch."

> **Recovery Case Detail:** "Vertical timeline component, one entry per audit event, each with a timestamp, a short bold event label (e.g., 'Policy approved'), and one line of plain-language explanation beneath it. A summary header above the timeline shows transaction amount, customer tenure, current state as a large status pill, and final outcome if terminal. No exposed raw JSON, no chain-of-thought text blocks — only the distilled rationale sentences."

> **Escalation Queue:** "Similar dense table to the Risk Queue, but each row surfaces the escalation reason prominently (amount threshold / repeated failure / ambiguous diagnosis / malformed output) as the first column, with a clear 'Resolve' action button per row leading to a small resolution form (outcome: recovered / written off, optional note)."

> **Batch Evaluation:** "A single clean metrics table plus a small bar chart comparing recovery rate across our system and each baseline strategy, side by side, same scale. A monospace code block beneath showing the exact reproducible command and the seed used. This screen should look closer to a scientific results table than a marketing dashboard — restraint over flourish."

All prompts specify accessible contrast (WCAG AA minimum), keyboard-navigable tables, and no element whose value cannot be traced to a backend field, consistent with Constitution §10's ban on fake buttons.

## X. Backend Architecture

FastAPI modular monolith (Phase 1 Option 1, unchanged):

```mermaid
graph TD
  A[Ingestion module] --> B[Diagnosis module<br/>rules + LLM]
  B --> C[Decision module<br/>intervention proposal]
  C --> D[Policy Engine<br/>deterministic]
  D -->|approve| E[Tool Execution module]
  D -->|reject| F[State Machine:<br/>ESCALATED / STOPPED]
  E --> G[Outcome Handler]
  G --> H[State Machine]
  H --> I[(PostgreSQL)]
  I --> J[Audit/Metrics API]
  J --> K[Frontend]
```

Internal module boundaries: `ingestion/`, `diagnosis/`, `policy_engine/`, `tools/`, `state_machine/`, `audit/`, `api/` — a single deployable service, clearly separated internally, matching Constitution §8's "avoid unnecessary microservices."

## Y. AI Architecture

**Model-provider abstraction** (swappable, not hardcoded to one vendor) sits behind a single interface used only by the Diagnosis and Decision modules.

**Structured output schemas** (all fields required unless noted; malformed output = validation failure → Section N fallback):

```
Diagnosis {
  recovery_case_id: string
  category: enum[transient_network, bank_timeout, insufficient_funds,
                  expired_instrument, soft_risk_decline, hard_decline,
                  ambiguous]
  confidence: float [0,1]
  rationale_summary: string (concise, ≤ 240 chars, no chain-of-thought)
}

InterventionProposal {
  recovery_case_id: string
  action: enum[immediate_retry, delayed_retry, alt_method_prompt,
               customer_notification, support_escalation, no_action]
  rationale_summary: string (≤ 240 chars)
}

PolicyDecision {          // produced by deterministic code, not the LLM
  intervention_id: string
  approved: bool
  reason: string
}

ToolExecution {           // produced by deterministic code
  policy_decision_id: string
  tool_name: string
  parameters: object
  result_status: enum[success, failure, timeout]
}

RecoveryOutcome {          // produced by deterministic simulation/result handler
  recovery_case_id: string
  recovered: bool
  amount: number
}
```

**Fallback/timeout handling:** LLM call timeout or schema-validation failure → the case is routed to the rules-only diagnosis path if a deterministic rule exists for the raw failure code, otherwise auto-escalated with reason `"ai_output_unavailable_or_invalid"`. **Never** does a malformed or missing LLM response result in a default "retry" action — the fail-safe default is always the safest action (escalate or no-op), never the most aggressive one.

## Z. Observability

- Every state transition and policy decision emits a structured `audit_events` row (Section V) — this is the primary observability surface, not application logs.
- Batch-level metrics (Section T) are computed once per `batch_run` and never hand-edited.
- **Graphify / architectural-context tooling:** see the dedicated section below — its status must be stated honestly rather than assumed.

### Graphify — Verification Status **[UNVERIFIED — NOT ACCESSIBLE IN THIS SESSION]**

Per your instruction, I inspected this environment directly before writing anything about Graphify, rather than assuming its capabilities:

- I ran `tool_search` for Graphify-related tools and `search_mcp_registry` for a Graphify connector — **neither returned a Graphify tool or connector in this conversation.**
- I checked the local container filesystem and global npm packages for any Graphify installation — **none found** (only an unrelated `graphviz` npm package was present, which is a different, generic graph-drawing library, not Graphify).
- Prior conversations (per my memory of past sessions with you) describe you using a Graphify MCP server with `graph_stats` and `god_nodes` tools for codebase analysis. That is a recollection of *past* usage, not a verified capability *in this session* — I cannot currently inspect its actual input/output format, supported graph types, or API surface, and I will not describe or design around capabilities I haven't verified firsthand.

**What this means for this spec:** I am not incorporating Graphify into the required architecture, because doing so would mean designing against assumed capabilities, which the Constitution and this brief both explicitly forbid ("DO NOT assume what Graphify can do... only use verified capabilities").

**Conditional plan, contingent on verification:** If you reconnect the Graphify MCP server in a session where it's available, the concrete next step is: run its actual introspection commands (whatever `graph_stats`/`god_nodes` or equivalent actually expose), document real input/output formats, and only then decide whether it can represent (a) an **Engineering Graph** (repo → files → modules → functions → tests) for change-impact analysis during Phase 5 onward, and/or (b) a **Runtime/Agent Graph** (event → diagnosis → decision → policy → tool → outcome → audit) for visualizing the recovery lifecycle itself. Until that verification happens, both remain **[DESIGN ASSUMPTION — CONTINGENT, NOT ADOPTED]**, and Graphify is not treated as required production or engineering-workflow infrastructure for Recoup. It should not be forced in "because it's available," per your own instruction — and right now, it isn't even confirmed to be available here.

**Recommendation:** If Graphify integration matters to you for this project, open a session where the Graphify MCP connector is actually attached, and I'll do the real inspection before we design anything around it. I'd rather tell you this plainly now than fabricate a capability list.

## AA. Security Model

- No API keys, tokens, or credentials committed — environment variables only, `.env.example` provided with placeholder names only
- All external/customer-provided text (e.g., anything resembling customer-facing notification content) treated as untrusted input, never interpolated unsanitized into prompts or UI
- Authorization for every financial action enforced in the policy engine, outside the LLM (Constitution §18, NFR-03)
- Least-privilege: the tool layer only exposes the five typed tools in Section M — no generic "call any API" capability exists
- Prompt-injection resistance: any text originating from simulated customer/notification content is never allowed to alter policy engine behavior; the policy engine reads only structured fields (amount, attempt_count, diagnosis category), never free text

## AB. Failure Modes

| Failure | Handling |
|---|---|
| Malformed LLM output | Schema validation fails → fallback to rules-only or auto-escalate (never silently retry) |
| LLM API timeout/outage | Same fallback path; system remains functional in degraded (rules-only) mode |
| Tool execution timeout | Treated as a system fault, separate retry budget from business retries, logged distinctly in audit trail |
| Duplicate event received | Policy engine idempotency check rejects it; logged as ignored-duplicate, no new action |
| Database write failure mid-transition | Transition not committed; case remains in prior state; retried on next processing pass |
| Policy engine bug (hypothetical) | Caught by the adversarial test suite (Section AC) before it reaches demo/production |
| Already-recovered case re-processed | Rejected at policy-check stage, explicit `already_recovered` reason logged |

## AC. Testing Strategy

- **Unit tests:** policy engine rules (each guardrail tested in isolation), state machine transitions (each allowed/forbidden transition), data model constraints
- **Integration tests:** full case lifecycle from ingestion to terminal state, for each of the six intervention-taxonomy outcomes
- **Agent/tool tests:** structured-output schema validation against both well-formed and deliberately malformed LLM responses
- **Guardrail adversarial tests (mandatory, per Constitution §16):**
  - duplicate payment event
  - repeated payment failure exceeding max_retries
  - already-recovered payment reprocessed
  - invalid/malformed transaction data
  - expired/terminal transaction receiving a proposed retry
  - simulated API timeout
  - malformed AI output (missing field, invalid enum value)
  - unauthorized tool call attempt (bypassing policy engine — must be structurally impossible, not just blocked)
  - maximum retry reached mid-batch
  - policy violation attempt (proposed action outside eligibility)
  - high-value transaction correctly routed to escalation, not auto-retry
  - conflicting customer context (e.g., customer with a prior fraud flag but a currently transient-looking failure)
- **End-to-end smoke test:** one full batch run, seed-fixed, asserting the final metrics match a checked-in expected-output fixture

## AD. Demo Scenario (concrete script skeleton — final pitch writing deferred, per your Phase 2 brief section 18)

1. Run the batch command live (or show a pre-recorded run for time) — batch of N synthetic cases loads.
2. Executive Overview: revenue at risk (₹X), recovered (₹Y), recovery rate (Z%), our system vs. baselines chart.
3. Click into Case #1 (transient network failure): full timeline — detected → diagnosed → retry approved → succeeded → RECOVERED.
4. Click into Case #2: retry proposed a 4th time → policy engine rejects → STOPPED. Read the exact reason aloud from the audit trail.
5. Click into Case #3: high-value soft decline → policy engine escalates rather than auto-retries → Escalation Queue shows it, reason visible.
6. Batch Evaluation screen: same numbers as the reproducible CLI command, side-by-side with baseline strategies, proving the AI-diagnosis approach outperforms retry-everything and rules-only on this batch.
7. 10-second architecture diagram close, guardrail layer explicitly visible.

## AE. 5-Minute Pitch Structure (timing skeleton, not final script)

| Segment | Time |
|---|---|
| Problem (revenue silently leaks through undiagnosed failures) | 0:00–0:30 |
| Solution thesis (diagnose, then act, then prove it) | 0:30–1:00 |
| Live/recorded demo — detection through recovery | 1:00–2:30 |
| Stopping rule + escalation cases shown explicitly | 2:30–3:15 |
| Batch metrics + baseline comparison (the "why AI, not just rules" proof) | 3:15–4:00 |
| Architecture + guardrail diagram | 4:00–4:30 |
| Close: what's real vs. synthetic, what's next | 4:30–5:00 |

## AF. Repository Structure

```
recoup/
├── README.md
├── LICENSE
├── .env.example
├── .gitignore
├── docs/
│   ├── architecture.md
│   ├── challenge-analysis.md      (Phase 1 output, this + prior doc)
│   ├── product-spec.md            (this document)
│   ├── evaluation.md
│   └── demo.md
├── backend/
│   ├── ingestion/
│   ├── diagnosis/
│   ├── policy_engine/
│   ├── tools/
│   ├── state_machine/
│   ├── audit/
│   └── api/
├── frontend/
│   └── (Next.js app, screens per Section W)
├── data/
│   ├── generator/                 (synthetic data generator, seeded)
│   └── README.md                  (explicit synthetic-data disclosure)
├── tests/
│   ├── unit/
│   ├── integration/
│   └── guardrail_adversarial/
└── scripts/
    ├── run_batch.sh
    └── run_evaluation.sh
```

## AG. Development Milestones

Mapped onto Phase 1's Section 14 phase table — condensed to concrete milestones:

| Milestone | Maps to Phase | Exit signal |
|---|---|---|
| M1 — Data model + synthetic generator working, sample batch inspected by hand | 4 | Generator produces all required case categories with preserved ground truth |
| M2 — Backend skeleton + policy engine unit-tested | 5–7 | All guardrail unit tests pass |
| M3 — AI layer wired in, structured outputs validated | 6 | Diagnosis accuracy measurable against ground truth on a sample batch |
| M4 — Full case lifecycle working end-to-end via API (no UI yet) | 9 (partial) | One case traceable start to terminal state via API calls alone |
| M5 — Frontend MVP screens wired to real backend | 8–9 | All 5 MVP screens render real data, correct loading/empty/error states |
| M6 — Evaluation + baseline comparison reproducible | 10 | `run_evaluation.sh` produces the same numbers twice in a row |
| M7 — Full test suite + security pass | 11–12 | Adversarial suite green, secret scan clean |
| M8 — Demo recorded, docs finished | 13–14 | 5-minute video matches Section AE structure |
| M9 — Final audit + freeze | 15–16 | Constitution §21 checklist fully passed |

## AH. Acceptance Criteria

- No financial action can bypass policy validation — enforced structurally (tools are only callable from the policy-approval path, not directly from the diagnosis/decision modules).
- Agent cannot exceed the configured retry limit — verified by adversarial test.
- A duplicate event cannot create a duplicate recovery action — verified by adversarial test.
- Successful recovery terminates the workflow (no further actions on a `RECOVERED` case) — verified by adversarial test.
- Every escalation produces an audit event.
- Every executed intervention produces an audit event, with no missing required fields.
- Batch metrics are reproducible byte-for-byte (or numerically identical) across repeated runs with the same seed.
- Every UI-displayed value traces to a real backend/database field — no hardcoded display numbers.
- Malformed LLM output cannot directly trigger a tool execution — verified by adversarial test.
- Every final metric shown in the demo can be regenerated from the checked-in repository code alone, without external services beyond the LLM API.

## API Contract (Section 12 detail)

Representative endpoints (full set expands during Phase 5, this establishes the pattern):

| Method | Path | Purpose | Auth | Idempotency | DB effect | Audit effect |
|---|---|---|---|---|---|---|
| POST | `/batches` | Trigger a new batch run (generate + process) | None (MVP, local-only) | Batch id is unique per call | Creates `batch_runs`, `recovery_cases`, etc. | One `audit_event` per state transition generated |
| GET | `/batches/{id}/metrics` | Fetch computed batch metrics | None | Read-only | None | None |
| GET | `/cases?state=&batch_id=` | List cases for the queue screens | None | Read-only | None | None |
| GET | `/cases/{id}` | Full case detail + audit timeline | None | Read-only | None | None |
| POST | `/cases/{id}/escalations/{id}/resolve` | Human resolves an escalated case | None (MVP) | Resolution is a one-time transition; re-calling on an already-resolved escalation is rejected | Updates `escalations`, transitions case to terminal state | Emits `STATE_TRANSITION` audit event |

Errors follow a consistent typed error envelope (`{error_code, message}`); the frontend never infers state from an error — it displays exactly what the API returns.

## Architecture Document — Diagrams (Section 16)

**System / data flow** — see Section X mermaid diagram (module-level).

**Agent flow:**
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

**State machine:** see Section Q (rendered as text state diagram; Mermaid `stateDiagram-v2` can be generated in Phase 3 once the exact enum names are finalized in code).

## Final Phase 2 Output

**PHASE 2 STATUS: READY FOR ARCHITECTURE IMPLEMENTATION**
*(with one open item below that should be resolved before or during Phase 3, not blocking the spec itself)*

**ARCHITECTURE:** Modular Monolith (unchanged, confirmed appropriate for the finalized scope above)

**DIRECTION:** Payment degradation → root cause → recovery (unchanged)

**GRAPHIFY:** Not verified as available in this session. No fabricated capabilities used. Conditional integration plan documented in Section Z; not adopted into the required architecture. Treated as an optional engineering-workflow aid, contingent on future verification — never as production infrastructure.

**STITCH:** 5 MVP screens finalized (Executive Overview, Revenue-at-Risk Queue, Recovery Case Detail, Escalation Queue, Batch Evaluation) + 1 POST-MVP (Policy Configuration). Exact prompts provided in Section W.

**MVP:** Detection → diagnosis → bounded intervention selection → policy-gated execution → batch metrics → ≥1 stopping-rule case → ≥1 escalation case → full audit trail → baseline comparison against retry-everything, fixed-schedule, and rules-only strategies.

**TOP 10 RISKS:**
1. No official dataset/API confirmed — synthetic data quality is the entire credibility question.
2. LLM structured-output reliability under time pressure.
3. Guardrail bugs that would violate acceptance criteria if not caught before demo.
4. Demo time budget (5 minutes is tight for detect→diagnose→act→measure→escalate→stop→audit).
5. Scope creep back into abandonment/receivables sub-domains diluting Direction A depth.
6. Baseline comparison implementation is new work not in Phase 1 MVP — adds real scope.
7. Graphify unavailability means no automated architectural-drift detection during build — mitigated by disciplined manual phase gates already defined.
8. Frontend polish competing for time against backend correctness — mitigated by Section AG milestone ordering (backend-correct before UI-wired).
9. Reproducibility regressions if the seed or generator changes late in development without re-verifying the demo numbers.
10. Unknown judging weights mean the baseline-comparison emphasis is our best inference, not a confirmed priority.

**OPEN QUESTIONS (genuinely unresolved):**
- Solo or team submission? (Not yet answered by you.)
- Rough timeline/deadline you're working against? (Not yet answered.)
- Do you want Graphify integration pursued at all for this project, given it's currently unverified/unavailable — or should it be dropped from scope entirely?
- Any additional official Track 3 material beyond the public page, if one surfaces before Phase 3?

**NEXT PHASE:** Phase 3 — Architecture Implementation (still no application code until you approve this specification and answer the open questions above).
