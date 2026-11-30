"""Tests for the application settings (telemetry_pipeline.config).

_env_file=None stops Settings from reading the local .env file, so the tests use
only the values given here and pass on every computer.
"""

from typing import Any

import pytest
from pydantic import ValidationError

from telemetry_pipeline.config import Settings

REQUIRED: dict[str, Any] = {
    "postgres_user": "telemetry_admin",
    "postgres_password": "test-only-password",
    "postgres_db": "telemetry",
}


@pytest.fixture(autouse=True)
def no_postgres_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove POSTGRES_* variables from the environment for each test.

    monkeypatch restores the environment after the test.
    """
    for name in ("POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB", "POSTGRES_HOST", "POSTGRES_PORT"):
        monkeypatch.delenv(name, raising=False)


def test_database_url_is_built_from_postgres_settings() -> None:
    settings = Settings(_env_file=None, **REQUIRED)

    url = settings.database_url.render_as_string(hide_password=False)

    assert url == (
        "postgresql+psycopg://telemetry_admin:test-only-password@127.0.0.1:5432/telemetry"
        "?connect_timeout=5"
    )


def test_connection_attempt_has_a_time_limit() -> None:
    settings = Settings(_env_file=None, **REQUIRED)

    assert settings.database_url.query["connect_timeout"] == "5"


def test_host_and_port_can_be_changed() -> None:
    settings = Settings(_env_file=None, **REQUIRED, postgres_host="db", postgres_port=5433)

    assert settings.database_url.host == "db"
    assert settings.database_url.port == 5433


def test_password_is_hidden_when_printed() -> None:
    settings = Settings(_env_file=None, **REQUIRED)

    assert "test-only-password" not in repr(settings)
    assert "test-only-password" not in str(settings.database_url)


@pytest.mark.parametrize("missing", ["postgres_user", "postgres_password", "postgres_db"])
def test_missing_required_setting_is_rejected(missing: str) -> None:
    values = {name: value for name, value in REQUIRED.items() if name != missing}

    with pytest.raises(ValidationError):
        Settings(_env_file=None, **values)


def test_empty_password_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **(REQUIRED | {"postgres_password": ""}))