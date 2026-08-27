# Synthetic Data Disclosure

**Every customer, payment, and failure record produced by `data/generator/`
is synthetic** — deterministically generated from a fixed random seed. No
real Razorpay production data, real customer data, or real transaction
history is used anywhere in this repository, because none has been made
available (see `docs/challenge-analysis.md` — Section 8/Unknowns).

The generator (Milestone M1, not yet implemented as of this Phase 3
checkpoint) will preserve hidden ground truth (true root cause, true
recoverability) separately from what the agent is shown, so diagnosis and
intervention quality can be measured honestly rather than circularly. See
Phase 2 Section S for the full design.
