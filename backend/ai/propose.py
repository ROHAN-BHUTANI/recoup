"""
The documented fallback path, as code: ask a provider for a diagnosis and an intervention; if it
cannot produce a valid pair (malformed output, API failure), return no proposals so the policy
engine receives None and escalates. A failed or invalid model answer is never turned into an
action.

Unknown failure codes are not sent to a model at all. A first live run showed a model will guess a
cause from a code's wording (`gateway_error_77` became a "transient network error" and a retry).
A code the system has no defined meaning for is ambiguous by definition, so it goes straight to
support escalation by rule.
"""
from __future__ import annotations

from dataclasses import dataclass

from backend.ai.provider import (
    KNOWN_FAILURE_CODES,
    MalformedAIOutputError,
    ModelProvider,
    ProviderUnavailableError,
)
from backend.models.diagnosis import DiagnosisCategory, DiagnosisSource
from backend.models.intervention import InterventionAction
from backend.schemas.ai_contracts import DiagnosisProposal, InterventionProposal


@dataclass(frozen=True)
class ProposalResult:
    diagnosis: DiagnosisProposal | None
    intervention: InterventionProposal | None
    failure: str | None  # None on success, else the error class name (never raw model text)
    model_called: bool = True


def propose(
    provider: ModelProvider, recovery_case_id: int, failure_code: str, context: dict
) -> ProposalResult:
    if failure_code not in KNOWN_FAILURE_CODES:
        return ProposalResult(
            diagnosis=DiagnosisProposal(
                recovery_case_id=recovery_case_id,
                category=DiagnosisCategory.AMBIGUOUS,
                confidence=0.0,
                rationale_summary="Unrecognised failure code; not sent to a model.",
                source=DiagnosisSource.RULES,
            ),
            intervention=InterventionProposal(
                recovery_case_id=recovery_case_id,
                action=InterventionAction.SUPPORT_ESCALATION,
                rationale_summary="Unknown failure codes are escalated to a human.",
            ),
            failure=None,
            model_called=False,
        )

    diagnosis: DiagnosisProposal | None = None
    try:
        diagnosis = provider.diagnose(recovery_case_id, failure_code, context)
        intervention = provider.propose_intervention(recovery_case_id, diagnosis, context)
    except (MalformedAIOutputError, ProviderUnavailableError) as exc:
        return ProposalResult(diagnosis=diagnosis, intervention=None, failure=type(exc).__name__)
    return ProposalResult(diagnosis=diagnosis, intervention=intervention, failure=None)
