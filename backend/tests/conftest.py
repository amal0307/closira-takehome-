import os

# Set env vars BEFORE any app imports — pydantic-settings requires them
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("CELERY_BROKER_URL", "memory://")
os.environ.setdefault("CELERY_RESULT_BACKEND", "cache+memory://")

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
import app.routers.enquiry as enquiry_router


@pytest.fixture(scope="function")
def db_session():
    """Fresh in-memory SQLite DB per test, schema built from SQLAlchemy models."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session, monkeypatch):
    """TestClient with the DB swapped for the in-memory one and Celery tasks stubbed."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    # Stub Celery so .delay() and .apply_async() are no-ops in tests.
    # Worker behavior is covered indirectly by sop_matcher unit tests.
    mock_process = MagicMock()
    mock_process.delay = MagicMock(return_value=None)
    mock_followup = MagicMock()
    mock_followup.apply_async = MagicMock(return_value=None)

    monkeypatch.setattr(enquiry_router, "process_enquiry", mock_process)
    monkeypatch.setattr(enquiry_router, "send_followup", mock_followup)

    yield TestClient(app)

    app.dependency_overrides.clear()