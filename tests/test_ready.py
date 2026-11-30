"""Tests for the readiness endpoint GET /ready.

The database engine is replaced with simple fakes (test doubles) through FastAPI's
dependency_overrides, so these tests do not need a running PostgreSQL.
Tests against a real database come in skeleton step 3e.
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from telemetry_pipeline.api import app
from telemetry_pipeline.db import get_engine


class FakeConnection:
    """Connection that accepts any statement and does nothing."""

    def __enter__(self) -> "FakeConnection":
        return self

    def __exit__(self, *exc_info: object) -> None:
        return None

    def execute(self, statement: object) -> None:
        return None


class ReachableEngine:
    """Engine whose database always answers."""

    def connect(self) -> FakeConnection:
        return FakeConnection()


class UnreachableEngine:
    """Engine whose database is down: connecting fails the same way as in SQLAlchemy."""

    def connect(self) -> FakeConnection:
        raise OperationalError("SELECT 1", None, Exception("connection refused"))


@pytest.fixture(autouse=True)
def clear_dependency_overrides() -> Iterator[None]:
    """Run the test, then remove the overrides, so tests do not affect each other."""
    yield
    app.dependency_overrides.clear()


def test_ready_returns_ok_when_database_answers(client: TestClient) -> None:
    app.dependency_overrides[get_engine] = ReachableEngine

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_503_when_database_is_unreachable(client: TestClient) -> None:
    app.dependency_overrides[get_engine] = UnreachableEngine

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is not reachable"}