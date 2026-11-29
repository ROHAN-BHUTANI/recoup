"""
Policy engine (Phase 2 Section N). This is the ONLY component authorized to
approve an action. It is pure deterministic code: no LLM call happens
anywhere in this module, and nothing here can be overridden by AI output.

Structural guarantee: PolicyDecisionResult.approved is the single boolean
that backend/tools/* consult before executing. A tool that executes without
a corresponding approved PolicyDecisionResult is, by construction, not
reachable through the normal case-processing pipeline (see
backend/state_machine/machine.py — EXECUTING is only reachable from an
approved POLICY_CHECK).
"""
from __future__ import annotations

from dataclasses import dataclass

from backend.models.diagnosis import DiagnosisCategory
from backend.models.intervention import InterventionAction
from backend.schemas.ai_contracts import InterventionProposal, PolicyDecisionResult


@dataclass(frozen=True)
class CaseContext:
    """Everything the policy engine needs, and nothing it doesn't. Notably:
    no free-text field is accepted here, only structured values -- this is
    the prompt-injection boundary described in Phase 2 Section AA. Any
    customer-facing free text never reaches this dataclass."""
    amount: float
    attempt_number: int          # attempts already made, before this proposal
    is_eligible: bool            # not refunded/disputed/already-terminal
    already_recovered: bool
    is_duplicate_event: bool


@dataclass(frozen=True)
class PolicyConfig:
    max_retries: int
    escalation_amount_threshold: float


class PolicyEngine:
    def __init__(self, config: PolicyConfig) -> None:
        self._config = config

    def evaluate(
        self,
        proposal: InterventionProposal | None,
        context: CaseContext,
        diagnosis_category: DiagnosisCategory | None = None,
    ) -> PolicyDecisionResult:
        """
        `proposal` is None when the AI layer produced malformed output (schema
        validation failed upstream) -- this is the fallback path, and it is
        ALWAYS routed to escalation, never to a default retry. This is the
        single most important line in the file: a missing/invalid proposal
        must never be treated as permission to act.
        """
        if proposal is None:
            return PolicyDecisionResult(
                intervention_id=None, approved=False, reason="ai_output_unavailable_or_invalid"
            )

        if context.is_duplicate_event:
            return PolicyDecisionResult(
                intervention_id=None, approved=False, reason="duplicate_event_ignored"
            )

        if context.already_recovered:
            return PolicyDecisionResult(
                intervention_id=None, approved=False, reason="already_recovered"
            )

        if not context.is_eligible:
            return PolicyDecisionResult(
                intervention_id=None, approved=False, reason="ineligible_transaction_state"
            )

        if proposal.action in (
            InterventionAction.IMMEDIATE_RETRY,
            InterventionAction.DELAYED_RETRY,
        ):
            # Defence in depth: whatever a model proposes, a retry is never approved when the
            # diagnosis is "cannot tell" or "final refusal".
            if diagnosis_category in (DiagnosisCategory.AMBIGUOUS, DiagnosisCategory.HARD_DECLINE):
                return PolicyDecisionResult(
                    intervention_id=None, approved=False, reason="retry_not_allowed_for_diagnosis"
                )
            if context.attempt_number >= self._config.max_retries:
                return PolicyDecisionResult(
                    intervention_id=None, approved=False, reason="retry_limit_exceeded"
                )
            if (
                context.amount > self._config.escalation_amount_threshold
                # [DESIGN PROPOSAL] high-value transactions never get a silent
                # automated retry -- they go to a human, per Phase 2 Section N.
            ):
                return PolicyDecisionResult(
                    intervention_id=None, approved=False, reason="amount_exceeds_auto_threshold"
                )

        # support_escalation and no_action are always approvable -- they are
        # the system's own safety-valve actions and carry no financial risk
        # of their own; customer_notification and alt_method_prompt carry
        # low risk and are approved by default provided the eligibility
        # checks above already passed.
        return PolicyDecisionResult(intervention_id=None, approved=True, reason="approved")
