import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.db import Base
from backend import models  # noqa: F401  ensures all models are registered on Base


@pytest.fixture()
def db_session():
    """
    Fresh in-memory SQLite DB per test -- fully isolated, no shared state
    between tests, no dependency on a running Postgres server (none is
    available in this sandbox, see docs/environment-audit.md).
    """
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()
