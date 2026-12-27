"""Tests for the ETL (D42): result tables built from raw_events in the test database.

Events are stored with the same validation and INSERT as in the API (events.py,
storage.py), so the ETL reads rows shaped exactly like real ones.
Synthetic data only (D7).
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import pytest
from pydantic import TypeAdapter
from sqlalchemy import Engine, text

from telemetry_pipeline.etl import runner
from telemetry_pipeline.etl.runner import run_etl
from telemetry_pipeline.events import Event
from telemetry_pipeline.storage import insert_event

# Validates input the same way the API does: the model is chosen by event_type.
event_adapter = TypeAdapter(Event)


def store_events(engine: Engine, *events: dict[str, Any]) -> None:
    """Validate events like the API does and insert them into raw_events."""
    with engine.begin() as connection:
        for event in events:
            insert_event(connection, event_adapter.validate_python(event))


def result_rows(engine: Engine, table: str) -> list[dict[str, Any]]:
    """All rows of one result table, each as a dictionary: column name -> value."""
    with engine.connect() as connection:
        result = connection.execute(text(f"SELECT * FROM analytics.{table}"))
        return [dict(row) for row in result.mappings()]


def test_deaths_get_payload_fields_as_columns(
    db_engine: Engine, envelope: dict[str, Any], player_died_payload: dict[str, Any]
) -> None:
    # Another event of the same session, which must not become a death.
    heartbeat = envelope | {
        "event_id": "2c5f39cb-3ab2-4e4c-b4a6-f02ac6b8744c",
        "seq": 2,
        "event_type": "heartbeat",
        "segment": 3,
        "x": 1800.0,
        "y": -700.0,
    }
    store_events(db_engine, player_died_payload, heartbeat)

    counts = run_etl(db_engine)

    assert counts == {"deaths": 1}
    assert result_rows(db_engine, "deaths") == [
        {
            "event_id": UUID("1b4e28ba-2fa1-4d3b-a3f5-ef19b5a7633b"),
            "player_id": UUID("6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00"),
            "session_id": UUID("c0a8012e-7f3b-4e2a-8c1d-9a0b1c2d3e4f"),
            "seq": 1,
            "occurred_at": datetime(2026, 11, 24, 17, 40, tzinfo=UTC),
            "segment": 3,
            "x": 1750.0,
            "y": -700.0,
            "cause": "moving_block",
            "obstacle": "MB_Spikes2",
        }
    ]


def test_events_in_the_old_format_are_skipped(db_engine: Engine) -> None:
    # Events stored before D32 (schema_version 1, local databases only) have no
    # segment, cause or obstacle. Today's validation rejects them, so the row is
    # inserted with SQL directly.
    with db_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO raw_events (
                    event_id, event_type, schema_version, player_id, session_id,
                    seq, occurred_at, game_version, payload
                )
                VALUES (
                    gen_random_uuid(), 'player_died', 1, gen_random_uuid(), gen_random_uuid(),
                    0, now(), '0.1.0', '{"x": 1.0, "y": 2.0}'
                )
                """
            )
        )

    assert run_etl(db_engine) == {"deaths": 0}


def test_each_run_rebuilds_the_results(
    db_engine: Engine, player_died_payload: dict[str, Any]
) -> None:
    store_events(db_engine, player_died_payload)
    assert run_etl(db_engine) == {"deaths": 1}

    # A second run on the same data gives the same result, not a second copy.
    assert run_etl(db_engine) == {"deaths": 1}

    # Events deleted from raw_events (e.g. on a player's request, D38)
    # disappear from the results at the next run.
    with db_engine.begin() as connection:
        connection.execute(text("DELETE FROM raw_events"))
    assert run_etl(db_engine) == {"deaths": 0}


def test_failed_run_keeps_the_previous_results(
    db_engine: Engine, player_died_payload: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    store_events(db_engine, player_died_payload)
    run_etl(db_engine)

    # The data changes, and the next run fails after deaths.sql has already
    # rebuilt its table inside the transaction (the last step does not exist).
    with db_engine.begin() as connection:
        connection.execute(text("DELETE FROM raw_events"))
    monkeypatch.setattr(runner, "STEPS", (*runner.STEPS, "missing.sql"))
    with pytest.raises(FileNotFoundError):
        run_etl(db_engine)

    # The whole run was rolled back: the results of the previous run are intact.
    assert len(result_rows(db_engine, "deaths")) == 1