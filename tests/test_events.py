"""Tests for the telemetry event models."""

from typing import Any

import pytest
from pydantic import TypeAdapter, ValidationError

from telemetry_pipeline.events import PG_INTEGER_MAX, Event, PlayerDied

# Validates input the same way the API does: the model is chosen by event_type.
event_adapter = TypeAdapter(Event)


def test_valid_player_died_is_accepted(player_died_payload: dict[str, Any]) -> None:
    event = event_adapter.validate_python(player_died_payload)

    assert isinstance(event, PlayerDied)
    assert event.x == 1750.0
    assert event.y == -700.0


@pytest.mark.parametrize(
    "field",
    [
        "event_id",
        "player_id",
        "session_id",
        "seq",
        "occurred_at",
        "game_version",
        "schema_version",
        "event_type",
        "x",
        "y",
        "segment",
        "cause",
        "obstacle",
    ],
)
def test_missing_field_is_rejected(player_died_payload: dict[str, Any], field: str) -> None:
    del player_died_payload[field]

    with pytest.raises(ValidationError):
        event_adapter.validate_python(player_died_payload)


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"event_type": "player_jumped"}, id="unknown_event_type"),
        pytest.param({"occurred_at": "2026-11-24T17:40:00"}, id="time_without_timezone"),
        pytest.param({"schema_version": 1}, id="old_schema_version"),
        pytest.param({"seq": 0}, id="seq_zero"),
        pytest.param({"seq": PG_INTEGER_MAX + 1}, id="seq_above_integer_range"),
        pytest.param({"event_id": "not-a-uuid"}, id="invalid_uuid"),
        pytest.param({"game_version": ""}, id="empty_game_version"),
        pytest.param({"x": float("nan")}, id="non_finite_position"),
        pytest.param({"segment": 8}, id="segment_after_last_checkpoint"),
        pytest.param({"cause": "lava"}, id="unknown_death_cause"),
        pytest.param({"obstacle": ""}, id="empty_obstacle"),
        pytest.param({"cheat_mode": True}, id="unknown_field"),
    ],
)
def test_invalid_value_is_rejected(
    player_died_payload: dict[str, Any], overrides: dict[str, Any]
) -> None:
    with pytest.raises(ValidationError):
        event_adapter.validate_python(player_died_payload | overrides)