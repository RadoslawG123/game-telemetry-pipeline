"""HTTP API that receives gameplay telemetry events from the game."""

from fastapi import FastAPI, status

from telemetry_pipeline.events import Event

app = FastAPI(title="Game Telemetry API")


@app.get("/health")
async def health() -> dict[str, str]:
    """Liveness check: confirms that the API process is up and handling requests."""
    return {"status": "ok"}


@app.post("/events", status_code=status.HTTP_202_ACCEPTED)
async def receive_event(event: Event) -> dict[str, str]:
    """Accept one gameplay event from the game.

    FastAPI validates the request body against the event models and returns 422
    with the list of errors if it is invalid. The event is not stored yet:
    storage comes with the database (skeleton step 3).
    """
    return {"status": "accepted"}