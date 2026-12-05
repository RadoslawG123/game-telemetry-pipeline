"""Database engine (pool of connections to PostgreSQL) shared by the application."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine

from telemetry_pipeline.config import get_settings


@lru_cache
def get_engine() -> Engine:
    """Create the engine once, on first use, and reuse it.

    The engine keeps a pool of open connections, so a request does not pay for
    connecting to PostgreSQL every time. pool_pre_ping checks a connection before
    handing it out, so a database restart does not break the next request.

    hide_parameters keeps the values sent with a query (player and session IDs,
    positions) out of error messages, so database errors do not copy player data
    into the logs (D5).

    Creating the engine does not connect yet and happens only when the database is
    first needed, so importing the API (e.g. in tests of /health) does not require
    database settings.
    """
    return create_engine(
        get_settings().database_url,
        pool_pre_ping=True,
        hide_parameters=True,
    )