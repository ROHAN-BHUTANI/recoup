"""
FastAPI application entrypoint. As of the frontend-integration checkpoint:
cases, escalations, and dashboard routes are real (query the actual DB).
batches (generation) and evaluation (metrics) remain honest stubs pending
Milestones M1/M4/M6 -- this task explicitly did not extend into that work.
"""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, func

from backend.api.routes import audit, batches, cases, dashboard, escalations, evaluation
from backend.config import settings
from backend.db import create_all_tables, SessionLocal
from backend.models.batch_run import BatchRun

logger = logging.getLogger("recoup.startup")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup -----------------------------------------------------------
    # Always ensure tables exist (CREATE TABLE IF NOT EXISTS -- idempotent).
    create_all_tables()
    logger.info("Database tables ensured.")

    # Optionally seed demo data exactly once when the database is empty.
    # Gated behind RECOUP_SEED_ON_STARTUP so local dev is unaffected.
    if os.environ.get("RECOUP_SEED_ON_STARTUP", "").lower() in ("1", "true", "yes"):
        session = SessionLocal()
        try:
            row_count = session.execute(select(func.count()).select_from(BatchRun)).scalar()
            if row_count == 0:
                logger.info("Empty database detected — seeding demo data …")
                from scripts.seed_dev_cases import main as seed_main
                seed_main()
                logger.info("Demo data seeded successfully.")
            else:
                logger.info("Database already contains data — skipping seed.")
        except Exception:
            logger.exception("Error during startup seed check")
        finally:
            session.close()

    yield
    # --- shutdown (nothing to do) ------------------------------------------


app = FastAPI(title="Recoup", version="0.2.0-frontend-integration", lifespan=lifespan)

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
