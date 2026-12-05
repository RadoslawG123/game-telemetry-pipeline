"""Tests for the POST /events endpoint.

Detailed validation rules are covered in test_events.py, and splitting an event
into a table row in test_storage.py. These tests check which response the game
gets in each case. The database engine is replaced with fakes through
dependency_overrides (as in test_ready.py); tests against a real database come
in skeleton step 3e-2.
"""

from typing import Any
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from telemetry_pipeline.api import app
from telemetry_pipeline.db import get_engine


class FakeResult:
    """Result of a statement: only the number of affected rows is needed."""

    def __init__(self, rowcount: int) -> None:
        self.rowcount = rowcount


class FakeConnection:
    """Connection that records the parameters of each statement instead of running it."""

    def __init__(self, rowcount: int) -> None:
        self.rowcount = rowcount
        self.executed_parameters: list[dict[str, Any]] = []

    def __enter__(self) -> "FakeConnection":
        return self

    def __exit__(self, *exc_info: object) -> None:
        return None

    def execute(self, statement: object, parameters: dict[str, Any]) -> FakeResult:
        self.executed_parameters.append(parameters)
        return FakeResult(self.rowcount)


class FakeEngine:
    """Engine whose begin() always hands out the same FakeConnection.

    rowcount=1 makes every insert look like a new event, rowcount=0 like a duplicate.
    """

    def __init__(self, rowcount: int) -> None:
        self.connection = FakeConnection(rowcount)

    def begin(self) -> FakeConnection:
        return self.connection


class UnreachableEngine:
    """Engine whose database is down: starting a transaction fails as in SQLAlchemy."""

    def begin(self) -> FakeConnection:
        raise OperationalError("INSERT INTO raw_events", None, Exception("connection refused"))


def use_engine(engine: object) -> None:
    """Make the API use this fake instead of the real engine, until the test ends.

    The override returns this very object, so the test can look into it afterwards.
    The autouse fixture in conftest.py removes the override after each test.
    """
    app.dependency_overrides[get_engine] = lambda: engine


def test_new_event_is_stored_and_accepted(
    client: TestClient, player_died_payload: dict[str, Any]
) -> None:
    engine = FakeEngine(rowcount=1)
    use_engine(engine)

    response = client.post("/events", json=player_died_payload)

    assert response.status_code == 202
    assert response.json() == {"status": "accepted"}
    assert len(engine.connection.executed_parameters) == 1
    stored_row = engine.connection.executed_parameters[0]
    assert stored_row["event_id"] == UUID(player_died_payload["event_id"])


def test_duplicate_event_is_accepted_and_marked(
    client: TestClient, player_died_payload: dict[str, Any]
) -> None:
    use_engine(FakeEngine(rowcount=0))

    response = client.post("/events", json=player_died_payload)

    assert response.status_code == 202
    assert response.json() == {"status": "duplicate"}


def test_event_gets_503_when_database_is_unreachable(
    client: TestClient, player_died_payload: dict[str, Any]
) -> None:
    use_engine(UnreachableEngine())

    response = client.post("/events", json=player_died_payload)

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is not reachable"}


def test_invalid_event_is_rejected_without_using_the_database(
    client: TestClient, player_died_payload: dict[str, Any]
) -> None:
    engine = FakeEngine(rowcount=1)
    use_engine(engine)
    payload = player_died_payload | {"occurred_at": "2026-11-24T17:40:00"}

    response = client.post("/events", json=payload)

    assert response.status_code == 422
    assert engine.connection.executed_parameters == []


def test_unknown_event_type_is_rejected_by_discriminator(
    client: TestClient, player_died_payload: dict[str, Any]
) -> None:
    use_engine(FakeEngine(rowcount=1))
    payload = player_died_payload | {"event_type": "player_jumped"}

    response = client.post("/events", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "union_tag_invalid"