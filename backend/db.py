"""
Database engine/session setup. Deliberately backend-agnostic: the same
SQLAlchemy models run against SQLite (local dev / this assistant's own tests,
since no Postgres server is available in this sandbox — see
docs/environment-audit.md) or PostgreSQL (production), selected purely via
DATABASE_URL. No model should use a SQLite-only or Postgres-only type.
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from backend.config import settings


class Base(DeclarativeBase):
    """Shared declarative base for every ORM model in backend/models/."""


def _make_engine(database_url: str):
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    return create_engine(database_url, connect_args=connect_args, future=True)


engine = _make_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def create_all_tables() -> None:
    """
    Disposable schema creation for early development/testing (pre-Alembic).
    See docs/environment-audit.md: migrations are introduced once the schema
    stabilizes past milestone M1, not before.
    """
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
