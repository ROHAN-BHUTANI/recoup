"""
New route added during frontend integration. backend/evaluation/metrics.py
is still an interface stub (Milestone M6, explicitly out of scope for this
checkpoint per your instruction not to proceed into M1/M4/M6 work here).

This endpoint tells the truth about that rather than fabricating numbers:
it always returns available=False with a reason, until M6 lands. The
response shape is fully typed now so the frontend can be built against a
stable contract and will start rendering real numbers the moment M6 fills
this in -- no frontend changes will be needed then, only this function.
"""
from __future__ import annotations

from fastapi import APIRouter

from backend.schemas.api_contracts import EvaluationResponse

router = APIRouter()


@router.get("", response_model=EvaluationResponse)
def get_evaluation() -> EvaluationResponse:
    return EvaluationResponse(
        available=False,
        reason=(
            "Evaluation logic (Milestone M6) has not been implemented yet -- "
            "no synthetic batch generator (M1) has been run, so there is "
            "nothing to evaluate. This is not an error; it is the accurate "
            "current state."
        ),
    )
