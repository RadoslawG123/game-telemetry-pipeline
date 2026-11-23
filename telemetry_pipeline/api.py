"""HTTP API that receives gameplay telemetry events from the game."""

from fastapi import FastAPI

app = FastAPI(title="Game Telemetry API")


@app.get("/health")
async def health() -> dict[str, str]:
    """Liveness check: confirms that the API process is up and handling requests."""
    return {"status": "ok"}