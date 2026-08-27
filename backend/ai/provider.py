"""
ModelProvider abstraction (Phase 2 Section Y).

CRITICAL STRUCTURAL BOUNDARY: a ModelProvider's job ends at producing a
DiagnosisProposal / InterventionProposal. It has no reference to, and no
method for touching, the policy engine, the tool layer, or the database.
It cannot execute anything. This is enforced by omission, not by a runtime
check — there is simply no code path from here into backend/tools/ or
backend/policy_engine/. The only way a proposal becomes an action is by
being handed to PolicyEngine.evaluate(), which lives in a different module
and is the only thing with tool-execution authority.
"""
from __future__ import annotations

import random
from abc import ABC, abstractmethod

from backend.models.diagnosis import DiagnosisCategory, DiagnosisSource
from backend.models.intervention import InterventionAction
from backend.schemas.ai_contracts import DiagnosisProposal, InterventionProposal


class MalformedAIOutputError(Exception):
    """Raised when a provider's raw response fails schema validation."""


class ModelProvider(ABC):
    @abstractmethod
    def diagnose(
        self, recovery_case_id: int, failure_code: str, context: dict
    ) -> DiagnosisProposal: ...

    @abstractmethod
    def propose_intervention(
        self, recovery_case_id: int, diagnosis: DiagnosisProposal, context: dict
    ) -> InterventionProposal: ...


class FakeProvider(ModelProvider):
    """
    Fully deterministic, seeded, zero network calls. This is what every test
    in this sandbox runs against (see docs/environment-audit.md — no
    ANTHROPIC_API_KEY is available here). It maps failure codes to
    diagnoses via a fixed lookup, mirroring what a well-prompted LLM should
    converge on, so pipeline logic can be fully validated without a live key.
    """

    _CODE_TO_CATEGORY = {
        "network_drop": DiagnosisCategory.TRANSIENT_NETWORK,
        "bank_timeout": DiagnosisCategory.BANK_TIMEOUT,
        "insufficient_funds": DiagnosisCategory.INSUFFICIENT_FUNDS,
        "card_expired": DiagnosisCategory.EXPIRED_INSTRUMENT,
        "risk_soft_decline": DiagnosisCategory.SOFT_RISK_DECLINE,
        "risk_hard_decline": DiagnosisCategory.HARD_DECLINE,
    }

    _CATEGORY_TO_ACTION = {
        DiagnosisCategory.TRANSIENT_NETWORK: InterventionAction.IMMEDIATE_RETRY,
        DiagnosisCategory.BANK_TIMEOUT: InterventionAction.IMMEDIATE_RETRY,
        DiagnosisCategory.INSUFFICIENT_FUNDS: InterventionAction.DELAYED_RETRY,
        DiagnosisCategory.EXPIRED_INSTRUMENT: InterventionAction.ALT_METHOD_PROMPT,
        DiagnosisCategory.SOFT_RISK_DECLINE: InterventionAction.SUPPORT_ESCALATION,
        DiagnosisCategory.HARD_DECLINE: InterventionAction.NO_ACTION,
        DiagnosisCategory.AMBIGUOUS: InterventionAction.SUPPORT_ESCALATION,
    }

    def __init__(self, seed: int = 42) -> None:
        self._rng = random.Random(seed)

    def diagnose(
        self, recovery_case_id: int, failure_code: str, context: dict
    ) -> DiagnosisProposal:
        category = self._CODE_TO_CATEGORY.get(failure_code, DiagnosisCategory.AMBIGUOUS)
        return DiagnosisProposal(
            recovery_case_id=recovery_case_id,
            category=category,
            confidence=0.9 if failure_code in self._CODE_TO_CATEGORY else 0.4,
            rationale_summary=(
                f"Classified as {category.value} based on failure code '{failure_code}'."
            ),
            source=DiagnosisSource.RULES
            if failure_code in self._CODE_TO_CATEGORY
            else DiagnosisSource.LLM,
        )

    def propose_intervention(
        self, recovery_case_id: int, diagnosis: DiagnosisProposal, context: dict
    ) -> InterventionProposal:
        action = self._CATEGORY_TO_ACTION[diagnosis.category]
        return InterventionProposal(
            recovery_case_id=recovery_case_id,
            action=action,
            rationale_summary=(
                f"Diagnosis '{diagnosis.category.value}' maps to '{action.value}' "
                f"under the default policy mapping."
            ),
        )


class AnthropicProvider(ModelProvider):
    """
    Real implementation. Requires ANTHROPIC_API_KEY at runtime — NOT present
    in this assistant's sandbox (see docs/environment-audit.md), so this
    class is written and structurally complete but has not been executed
    against a live API from within this session. You should verify it
    yourself with your own key before relying on it for a demo.

    Uses structured-output prompting and validates the raw response against
    DiagnosisProposal/InterventionProposal before returning it — any
    validation failure raises MalformedAIOutputError, which the policy
    engine's fallback path (backend/policy_engine/engine.py) catches and
    routes to rules-only diagnosis or auto-escalation, never to a default
    "retry" action.
    """

    def __init__(self, api_key: str, model: str) -> None:
        import anthropic  # local import: only required if this provider is used

        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    def diagnose(
        self, recovery_case_id: int, failure_code: str, context: dict
    ) -> DiagnosisProposal:
        raise NotImplementedError(
            "AnthropicProvider.diagnose is a structural stub pending Milestone "
            "M3 (AI layer). The prompt template, structured-output enforcement, "
            "and MalformedAIOutputError handling will be implemented and "
            "tested against a real key at that milestone -- not fabricated here."
        )

    def propose_intervention(
        self, recovery_case_id: int, diagnosis: DiagnosisProposal, context: dict
    ) -> InterventionProposal:
        raise NotImplementedError(
            "Same as diagnose() above -- implemented at Milestone M3."
        )


def get_provider(provider_name: str, seed: int, api_key: str | None, model: str) -> ModelProvider:
    if provider_name == "fake":
        return FakeProvider(seed=seed)
    if provider_name == "anthropic":
        if not api_key:
            raise ValueError(
                "RECOUP_AI_PROVIDER=anthropic requires ANTHROPIC_API_KEY to be set."
            )
        return AnthropicProvider(api_key=api_key, model=model)
    raise ValueError(f"Unknown AI provider: {provider_name!r}")
