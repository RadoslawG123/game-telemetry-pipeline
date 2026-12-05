"""HTTP API that receives gameplay telemetry events from the game."""

import logging
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from telemetry_pipeline.db import get_engine
from telemetry_pipeline.events import Event
from telemetry_pipeline.storage import insert_event

logger = logging.getLogger(__name__)

app = FastAPI(title="Game Telemetry API")


class EventResponse(BaseModel):
    """Body of the 202 response to POST /events.

    The game decides only by the status code (2xx: remove the event from its queue).
    The body tells people and logs whether the event was new or a duplicate.
    """

    status: Literal["accepted", "duplicate"]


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
def receive_event(
    event: Event, engine: Annotated[Engine, Depends(get_engine)]
) -> EventResponse:
    """Store one gameplay event from the game in raw_events (D27, D28).

    Responses:
    - 202 {"status": "accepted"}: the event was stored.
    - 202 {"status": "duplicate"}: an event with this event_id is already stored,
      e.g. the game sent it again after a lost response; nothing changes.
    - 422: the event is invalid. FastAPI checks it against the event models before
      this function runs, so the database is not used.
    - 503: the database is not reachable; the game should keep the event and retry.

    A plain `def` (D26): FastAPI runs it in a thread pool while it waits for the database.
    """
    try:
        # One transaction: committed when the block ends normally,
        # rolled back if an exception leaves the block.
        with engine.begin() as connection:
            stored = insert_event(connection, event)
    except OperationalError as error:
        # The database is down or the connection broke: a temporary problem.
        # Other database errors (e.g. a missing table) are bugs. They are not caught
        # here, so FastAPI answers 500 and the full error goes to the log.
        logger.warning("Event not stored, database is not reachable: %s", error)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not reachable",
        ) from error

    if not stored:
        # Usually a harmless resend. Many duplicates may mean a bug in the game's
        # UUID generator (D27). Only the event's ID and type are logged, no player
        # data (D5).
        logger.warning(
            "Duplicate event ignored: event_id=%s event_type=%s",
            event.event_id,
            event.event_type,
        )
        return EventResponse(status="duplicate")
    return EventResponse(status="accepted")