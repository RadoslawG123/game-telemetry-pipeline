"""Shared pytest fixtures, available to all tests in this directory without importing."""

from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from telemetry_pipeline.api import app


@pytest.fixture
def client() -> TestClient:
    """Test client that calls the app in-process, without a running server."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_dependency_overrides() -> Iterator[None]:
    """Run the test, then remove dependency overrides (fake engines).

    autouse=True: every test uses this fixture automatically, so an override set
    in one test never leaks into the next one.
    """
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def player_died_payload() -> dict[str, Any]:
    """Valid player_died event as the game would send it. Synthetic data only (D7)."""
    return {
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