"""Tests for turning events into raw_events rows (storage.py).

These tests need no database. Inserting rows into the real database is tested
through the API in test_api_events.py.
"""

import json
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from pydantic import TypeAdapter

from telemetry_pipeline.events import Event, EventBase
from telemetry_pipeline.storage import ENVELOPE_COLUMNS, event_to_row

# Validates input the same way the API does: the model is chosen by event_type.
event_adapter = TypeAdapter(Event)


def test_envelope_columns_match_event_base() -> None:
    # Fails when a field is added to EventBase: the new field then needs its own
    # column (a migration), a place in the INSERT and in ENVELOPE_COLUMNS.
    assert set(ENVELOPE_COLUMNS) == set(EventBase.model_fields) | {"event_type"}


def test_event_to_row_splits_envelope_and_payload(player_died_payload: dict[str, Any]) -> None:
    event = event_adapter.validate_python(player_died_payload)

    row = event_to_row(event)

    # pop() removes payload from row, so the rest can be compared as a whole.
    assert json.loads(row.pop("payload")) == {
        "x": 1750.0,
        "y": -700.0,
        "segment": 3,
        "cause": "moving_block",
        "obstacle": "MB_Spikes2",
    }
    assert row == {
        "event_id": UUID("1b4e28ba-2fa1-4d3b-a3f5-ef19b5a7633b"),
        "event_type": "player_died",
        "schema_version": 2,
        "player_id": UUID("6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00"),
        "session_id": UUID("c0a8012e-7f3b-4e2a-8c1d-9a0b1c2d3e4f"),
        "seq": 1,
        "occurred_at": datetime(2026, 11, 24, 17, 40, tzinfo=UTC),
        "game_version": "0.1.0",
    }