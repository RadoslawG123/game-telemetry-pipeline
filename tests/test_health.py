"""Tests for the health check endpoint."""

import pytest
from fastapi.testclient import TestClient

from telemetry_pipeline.api import app


@pytest.fixture
def client() -> TestClient:
    """Test client that calls the app in-process, without a running server."""
    return TestClient(app)


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}