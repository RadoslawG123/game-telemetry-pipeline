"""Tests for the POST /events endpoint.

Most tests use the real test database (fixture db_engine in conftest.py): they
send an event and then look at what was stored in raw_events. Detailed validation
rules are covered in test_events.py.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError

from telemetry_pipeline.api import app
from telemetry_pipeline.db import get_engine
from telemetry_pipeline.events import PG_INTEGER_MAX


def stored_events(engine: Engine) -> list[dict[str, Any]]:
    """All rows of raw_events, each as a dictionary: column name -> value."""
    with engine.connect() as connection:
        result = connection.execute(text("SELECT * FROM raw_events"))
        return [dict(row) for row in result.mappings()]


def test_new_event_is_stored(
    client: TestClient, db_engine: Engine, player_died_payload: dict[str, Any]
) -> None:
    response = client.post("/events", json=player_died_payload)

    assert response.status_code == 202
    assert response.json() == {"status": "accepted"}
    rows = stored_events(db_engine)
    assert len(rows) == 1
    row = rows[0]
    # received_at is set by the database at insert time, so only its type is checked.
    assert isinstance(row.pop("received_at"), datetime)
    assert row == {
        "event_id": UUID("1b4e28ba-2fa1-4d3b-a3f5-ef19b5a7633b"),
        "event_type": "player_died",
        "schema_version": 2,
        "player_id": UUID("6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00"),
        "session_id": UUID("c0a8012e-7f3b-4e2a-8c1d-9a0b1c2d3e4f"),
        "seq": 1,
        "occurred_at": datetime(2026, 11, 24, 17, 40, tzinfo=UTC),
        "game_version": "0.1.0",
        "payload": {
            "x": 1750.0,
            "y": -700.0,
            "segment": 3,
            "cause": "moving_block",
            "obstacle": "MB_Spikes2",
        },
    }

def test_largest_seq_is_stored(
    client: TestClient, db_engine: Engine, player_died_payload: dict[str, Any]
) -> None:
    # The upper limit of seq in events.py has to fit the integer column of
    # raw_events: otherwise the database would answer 500 and the event would be lost.
    response = client.post("/events", json=player_died_payload | {"seq": PG_INTEGER_MAX})

    assert response.status_code == 202
    assert stored_events(db_engine)[0]["seq"] == PG_INTEGER_MAX

def test_duplicate_event_is_stored_once(
    client: TestClient, db_engine: Engine, player_died_payload: dict[str, Any]
) -> None:
    first = client.post("/events", json=player_died_payload)
    second = client.post("/events", json=player_died_payload)

    assert first.json() == {"status": "accepted"}
    assert second.status_code == 202
    assert second.json() == {"status": "duplicate"}
    assert len(stored_events(db_engine)) == 1


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"occurred_at": "2026-11-24T17:40:00"}, id="time_without_timezone"),
        pytest.param({"event_type": "player_jumped"}, id="unknown_event_type"),
    ],
)
def test_invalid_event_is_rejected_and_not_stored(
    client: TestClient,
    db_engine: Engine,
    player_died_payload: dict[str, Any],
    overrides: dict[str, Any],
) -> None:
    response = client.post("/events", json=player_died_payload | overrides)

    assert response.status_code == 422
    assert stored_events(db_engine) == []


class UnreachableEngine:
    """Engine whose database is down: starting a transaction fails as in SQLAlchemy.

    The real test database cannot easily be switched off in the middle of the
    tests, so this one case uses a fake.
    """

    def begin(self) -> None:
        raise OperationalError("INSERT INTO raw_events", None, Exception("connection refused"))


def test_event_gets_503_when_database_is_unreachable(
    client: TestClient, player_died_payload: dict[str, Any]
) -> None:
    app.dependency_overrides[get_engine] = UnreachableEngine

    response = client.post("/events", json=player_died_payload)

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is not reachable"}

# One valid example of every event type of D32 except player_died, which is
# tested above: the fields specific to the type, as the game sends them.
# coin_secured is there twice: at a checkpoint and at the end of the level (LEVEL_END = 8).
EVENT_EXAMPLES = [
    pytest.param("session_started", {}, id="session_started"),
    pytest.param("level_started", {"mode": "new_game", "segment": 0}, id="level_started"),
    pytest.param("checkpoint_reached", {"checkpoint": 3}, id="checkpoint_reached"),
    pytest.param("level_completed", {"game_time": 845, "deaths": 37, "coins": 5}, id="level_completed"),
    pytest.param("game_paused", {"reason": "window_close"}, id="game_paused"),
    pytest.param("game_resumed", {}, id="game_resumed"),
    pytest.param("level_exited", {"segment": 2, "x": -3000.5, "y": 12.0}, id="level_exited"),
    pytest.param("heartbeat", {"segment": 5, "x": 1800.0, "y": -650.0}, id="heartbeat"),
    pytest.param("coin_picked", {"coin": 4, "segment": 4}, id="coin_picked"),
    pytest.param("coin_secured", {"coins": [2, 3], "checkpoint": 4}, id="coin_secured_at_checkpoint"),
    pytest.param("coin_secured", {"coins": [7], "checkpoint": 8}, id="coin_secured_at_level_end"),
    pytest.param("coin_lost", {"coins": [5]}, id="coin_lost"),
]


@pytest.mark.parametrize(("event_type", "fields"), EVENT_EXAMPLES)
def test_every_event_type_is_stored(
    client: TestClient,
    db_engine: Engine,
    envelope: dict[str, Any],
    event_type: str,
    fields: dict[str, Any],
) -> None:
    response = client.post("/events", json=envelope | {"event_type": event_type} | fields)

    assert response.status_code == 202
    rows = stored_events(db_engine)
    # The type goes to its column, the type's own fields to payload unchanged.
    assert [(row["event_type"], row["payload"]) for row in rows] == [(event_type, fields)] 