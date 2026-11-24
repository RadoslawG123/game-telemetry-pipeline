"""Tests for the POST /events endpoint.

Detailed validation rules are covered in test_events.py. These tests check
that the endpoint is wired to the event models correctly.
"""

from typing import Any

from fastapi.testclient import TestClient


def test_valid_event_is_accepted(client: TestClient, player_died_payload: dict[str, Any]) -> None:
    response = client.post("/events", json=player_died_payload)

    assert response.status_code == 202
    assert response.json() == {"status": "accepted"}


def test_invalid_event_is_rejected(client: TestClient, player_died_payload: dict[str, Any]) -> None:
    payload = player_died_payload | {"occurred_at": "2026-11-24T17:40:00"}

    response = client.post("/events", json=payload)

    assert response.status_code == 422


def test_unknown_event_type_is_rejected_by_discriminator(
    client: TestClient, player_died_payload: dict[str, Any]
) -> None:
    payload = player_died_payload | {"event_type": "player_jumped"}

    response = client.post("/events", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "union_tag_invalid"