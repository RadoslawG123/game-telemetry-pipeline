"""Shared pytest fixtures, available to all tests in this directory without importing."""

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import OperationalError

from telemetry_pipeline.api import app
from telemetry_pipeline.config import get_settings
from telemetry_pipeline.db import get_engine

# Repository root: alembic.ini and .env are there.
REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def client() -> TestClient:
    """Test client that calls the app in-process, without a running server."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_dependency_overrides() -> Iterator[None]:
    """Run the test, then remove dependency overrides (e.g. the test database).

    autouse=True: every test uses this fixture automatically, so an override set
    in one test never leaks into the next one.
    """
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def session_db_engine() -> Iterator[Engine]:
    """Engine for the test database, built with the newest migrations (D29).

    The test database is a separate database in the same PostgreSQL container,
    named like POSTGRES_DB in .env with "_test" added (e.g. telemetry_test), so the
    tests never touch the development data. It is created once by hand (README).

    scope="session": this runs once per pytest run, not before every test.
    """
    settings = get_settings()
    test_db_name = f"{settings.postgres_db}_test"
    # A copy of the settings that differs only in the database name.
    test_settings = settings.model_copy(update={"postgres_db": test_db_name})
    engine = create_engine(test_settings.database_url, hide_parameters=True)

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except OperationalError as error:
        pytest.fail(
            f"Cannot connect to the test database {test_db_name!r}. Start the database "
            "(docker compose up -d) and create the test database once (see README).\n"
            f"{error}",
            pytrace=False,
        )

    # Build the tables with the same migrations as the other databases (D25):
    # the same command as "alembic upgrade head" typed by hand, only with
    # POSTGRES_DB pointing at the test database.
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=REPO_ROOT,
        env=os.environ | {"POSTGRES_DB": test_db_name},
        check=True,
    )

    yield engine
    engine.dispose()


@pytest.fixture
def db_engine(session_db_engine: Engine) -> Engine:
    """Test database with an empty raw_events table, used by the API in this test.

    The table is emptied before (not after) each test, so the data of the last
    test stays in place and can be inspected in psql when a test fails.
    """
    with session_db_engine.begin() as connection:
        connection.execute(text("TRUNCATE raw_events"))
    app.dependency_overrides[get_engine] = lambda: session_db_engine
    return session_db_engine


@pytest.fixture
def envelope() -> dict[str, Any]:
    """Envelope of a valid event (D18, D32), without event_type. Synthetic data only (D7)."""
    return {
        "event_id": "1b4e28ba-2fa1-4d3b-a3f5-ef19b5a7633b",
        "player_id": "6f1c2a9e-8d4b-4c1e-9b7a-2e5d3f4a1c00",
        "session_id": "c0a8012e-7f3b-4e2a-8c1d-9a0b1c2d3e4f",
        "seq": 1,
        "occurred_at": "2026-11-24T17:40:00Z",
        "game_version": "0.1.0",
        "schema_version": 2,
    }


@pytest.fixture
def player_died_payload(envelope: dict[str, Any]) -> dict[str, Any]:
    """Valid player_died event as the game would send it. Synthetic data only (D7)."""
    return envelope | {
        "event_type": "player_died",
        "x": 1750.0,
        "y": -700.0,
        "segment": 3,
        "cause": "moving_block",
        "obstacle": "MB_Spikes2",
    }