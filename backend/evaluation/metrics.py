"""
Evaluation architecture interface (Phase 2 Section T/U). Implementation
lands at Milestone M6, once the synthetic generator (M1) and full case
lifecycle (M4) exist to produce something to evaluate. Defining the
interface now lets M1-M4 be built against a stable contract.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BatchEvaluationResult:
    detection_quality: float
    diagnosis_accuracy: float
    intervention_quality: float
    revenue_at_risk: float
    revenue_recovered: float
    recovery_rate: float
    unnecessary_intervention_rate: float
    escalation_accuracy: float
    stopping_rule_compliance: float
    tool_reliability: float
    audit_completeness: float


def evaluate_batch(batch_run_id: int) -> BatchEvaluationResult:
    raise NotImplementedError("Implemented at Milestone M6, against real batch data.")


def compare_against_baselines(batch_seed: int) -> dict[str, BatchEvaluationResult]:
    """
    Runs recoup_hybrid + all three baselines (retry_everything,
    fixed_schedule, rules_only -- Phase 2 Section T) against the identical
    seeded batch and returns one BatchEvaluationResult per strategy.
    """
    raise NotImplementedError("Implemented at Milestone M6.")
