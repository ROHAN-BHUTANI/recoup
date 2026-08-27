from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.schemas.api_contracts import BatchCreateRequest, BatchCreateResponse

router = APIRouter()


@router.post("", response_model=BatchCreateResponse)
def create_batch(payload: BatchCreateRequest) -> BatchCreateResponse:
    """
    Route shape defined per Phase 2 API contract. Orchestration (generate ->
    process full case lifecycle -> compute metrics) is Milestone M4/M1 work,
    not yet wired in -- this deliberately raises rather than returning
    fabricated numbers, per Constitution's "no fake data in production
    paths" rule.
    """
    raise HTTPException(
        status_code=501,
        detail="Batch orchestration not yet implemented (Milestone M1/M4).",
    )


@router.get("/{batch_id}/metrics")
def get_batch_metrics(batch_id: int):
    raise HTTPException(
        status_code=501,
        detail="Batch metrics computation not yet implemented (Milestone M6).",
    )
