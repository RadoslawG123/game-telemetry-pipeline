"""HTTP API that receives gameplay telemetry events from the game."""

import logging
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from telemetry_pipeline.db import get_engine
from telemetry_pipeline.events import Event

logger = logging.getLogger(__name__)

app = FastAPI(title="Game Telemetry API")


@app.get("/health")
async def health() -> dict[str, str]:
    """Liveness check: confirms that the API process is up and handling requests."""
    return {"status": "ok"}


@app.get("/ready")
def ready(engine: Annotated[Engine, Depends(get_engine)]) -> dict[str, str]:
    """Readiness check: confirms that the API can reach the database (D17).

    A plain `def` (not `async def`), because the database driver is synchronous:
    FastAPI runs this function in a thread pool, so waiting for PostgreSQL does not
    block other requests.
    """
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        logger.warning("Readiness check failed: %s", error)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not reachable",
        ) from error
    return {"status": "ok"}


@app.post("/events", status_code=status.HTTP_202_ACCEPTED)
async def receive_event(event: Event) -> dict[str, str]:
    """Accept one gameplay event from the game.

    FastAPI validates the request body against the event models and returns 422
    with the list of errors if it is invalid. The event is not stored yet:
    storage comes with the database (skeleton step 3).
    """
    return {"status": "accepted"}