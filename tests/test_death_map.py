"""Test for reading death positions for the death map (death_map.py).

Drawing the chart is not tested (D29): only the query, which decides what data
the chart shows.
"""

from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from telemetry_pipeline.death_map import load_death_positions


def test_death_positions_are_read_from_stored_events(
    client: TestClient, db_engine: Engine, player_died_payload: dict[str, Any]
) -> None:
    # Two deaths stored through the API, the same way the game sends them.
    second_death = player_died_payload | {
        "event_id": "9d2f6c1a-3b4e-4f5a-8b6c-7d8e9f0a1b2c",
        "x": -4666.5,
        "y": 24.0,
    }
    assert client.post("/events", json=player_died_payload).status_code == 202
    assert client.post("/events", json=second_death).status_code == 202

    positions = load_death_positions(db_engine)

    # The order of rows is not defined without ORDER BY, so the list is sorted.
    assert sorted(positions) == [(-4666.5, 24.0), (1750.0, -700.0)]