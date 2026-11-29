"""
The documented fallback path, as code: ask a provider for a diagnosis and an
intervention; if it cannot produce a valid pair (malformed output, API failure),
return no proposals so the policy engine receives None and escalates. A failed
or invalid model answer is never turned into an action.
"""
from __future__ import annotations

from dataclasses import dataclass

from backend.ai.provider import MalformedAIOutputError, ModelProvider, ProviderUnavailableError
from backend.schemas.ai_contracts import DiagnosisProposal, InterventionProposal


@dataclass(frozen=True)
class ProposalResult:
    diagnosis: DiagnosisProposal | None
    intervention: InterventionProposal | None
    failure: str | None  # None on success, else the error class name (never raw model text)


def propose(
    provider: ModelProvider, recovery_case_id: int, failure_code: str, context: dict
) -> ProposalResult:
    diagnosis: DiagnosisProposal | None = None
    try:
        diagnosis = provider.diagnose(recovery_case_id, failure_code, context)
        intervention = provider.propose_intervention(recovery_case_id, diagnosis, context)
    except (MalformedAIOutputError, ProviderUnavailableError) as exc:
        return ProposalResult(diagnosis=diagnosis, intervention=None, failure=type(exc).__name__)
    return ProposalResult(diagnosis=diagnosis, intervention=intervention, failure=None)
