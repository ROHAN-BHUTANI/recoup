"""FastAPI dependency wiring, separate from backend/db.py's context-manager
form used by scripts/tests, so routes get a request-scoped session."""
from __future__ import annotations

from typing import Iterator

from sqlalchemy.orm import Session

from backend.db import SessionLocal


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
