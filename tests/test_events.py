"""Tests for the telemetry event models."""

from typing import Any

import pytest
from pydantic import TypeAdapter, ValidationError

from telemetry_pipeline.events import Event, PlayerDied

# Validates input the same way the API will: the model is chosen by event_type.
event_adapter = TypeAdapter(Event)


def make_player_died(**overrides: Any) -> dict[str, Any]:
    """Return a valid synthetic player_died payload; overrides replace or add fields."""
    payload = {
        "event_id": "1b4e28ba-2fa1-4d3b-a3f5-ef19b5a7633b",
        "player_id": "6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00",
        "session_id": "c0a8012e-7f3b-4e2a-8c1d-9a0b1c2d3e4f",
        "occurred_at": "2026-11-24T17:40:00Z",
        "game_version": "0.1.0",
        "schema_version": 1,
        "event_type": "player_died",
        "x": 1750.0,
        "y": -700.0,
    }
    payload.update(overrides)
    return payload


def test_valid_player_died_is_accepted() -> None:
    event = event_adapter.validate_python(make_player_died())

    assert isinstance(event, PlayerDied)
    assert event.x == 1750.0
    assert event.y == -700.0


@pytest.mark.parametrize(
    "field",
    [
        "event_id",
        "player_id",
        "session_id",
        "occurred_at",
        "game_version",
        "schema_version",
        "event_type",
        "x",
        "y",
    ],
)
def test_missing_field_is_rejected(field: str) -> None:
    payload = make_player_died()
    del payload[field]

    with pytest.raises(ValidationError):
        event_adapter.validate_python(payload)


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"event_type": "player_jumped"}, id="unknown_event_type"),
        pytest.param({"occurred_at": "2026-11-24T17:40:00"}, id="time_without_timezone"),
        pytest.param({"schema_version": 2}, id="unsupported_schema_version"),
        pytest.param({"event_id": "not-a-uuid"}, id="invalid_uuid"),
        pytest.param({"game_version": ""}, id="empty_game_version"),
        pytest.param({"x": float("nan")}, id="non_finite_position"),
        pytest.param({"cheat_mode": True}, id="unknown_field"),
    ],
)
def test_invalid_value_is_rejected(overrides: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        event_adapter.validate_python(make_player_died(**overrides))