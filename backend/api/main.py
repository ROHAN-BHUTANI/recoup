"""
FastAPI application entrypoint. As of the frontend-integration checkpoint:
cases, escalations, and dashboard routes are real (query the actual DB).
batches (generation) and evaluation (metrics) remain honest stubs pending
Milestones M1/M4/M6 -- this task explicitly did not extend into that work.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import audit, batches, cases, dashboard, escalations, evaluation
from backend.config import settings

app = FastAPI(title="Recoup", version="0.2.0-frontend-integration")

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(batches.router, prefix="/batches", tags=["batches"])
app.include_router(cases.router, prefix="/cases", tags=["cases"])
app.include_router(escalations.router, prefix="/escalations", tags=["escalations"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
app.include_router(evaluation.router, prefix="/evaluation", tags=["evaluation"])
app.include_router(audit.router, prefix="/audit-events", tags=["audit"])


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
