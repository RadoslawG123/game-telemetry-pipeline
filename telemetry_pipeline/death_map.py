"""Death map: positions of player deaths drawn over the level area.

Reads the player_died events from raw_events and saves a PNG chart with the
checkpoints marked. It closes the walking skeleton (D9): game -> API -> database
-> chart. The chart itself is a temporary view until the dashboard exists; the
query and the rules for level coordinates are meant to stay.

Usage (database running, .env in the current directory):
    python -m telemetry_pipeline.death_map
"""

from pathlib import Path

from matplotlib.figure import Figure
from sqlalchemy import Engine, text

from telemetry_pipeline.db import get_engine

# Where the chart is saved. output/ is in .gitignore: charts are made from
# player data, so they never land in the repository (D7).
OUTPUT_FILE = Path("output/death_map.png")

# Level coordinates: pixels, local to the Game node, y pointing down (D18).
# Bounds and landmark positions are copied from the game scene; they have to be
# updated if the level changes before v1.0-badanie (D3).
LEVEL_X = (-5470, 4802)
LEVEL_Y = (-1094, 3530)
LANDMARKS = {
    "CP1": (-4663, 32),
    "CP2": (-3458, 0),
    "CP3": (-2481, -448),
    "CP4": (5, -32),
    "CP5": (1733, -689),
    "CP6": (2818, 64),
    "CP7": (4391, 192),
    "Koniec": (3997, 3225),
}

# payload is a JSON document (D27): ->> returns a field as text, so it is cast
# to a number.
DEATH_POSITIONS = text(
    """
    SELECT (payload->>'x')::double precision AS x,
           (payload->>'y')::double precision AS y
    FROM raw_events
    WHERE event_type = 'player_died'
    """
)


def load_death_positions(engine: Engine) -> list[tuple[float, float]]:
    """Return the (x, y) position of every player death stored in raw_events."""
    with engine.connect() as connection:
        return [(row.x, row.y) for row in connection.execute(DEATH_POSITIONS)]


def plot_death_map(positions: list[tuple[float, float]], path: Path) -> None:
    """Draw the deaths and the landmarks over the level area and save a PNG file."""
    figure = Figure(figsize=(14, 7))
    axes = figure.subplots()

    if positions:
        death_x, death_y = zip(*positions)
        # Semi-transparent points: places with many deaths come out darker.
        axes.scatter(death_x, death_y, s=25, color="red", alpha=0.4, label="śmierć gracza")

    landmark_x, landmark_y = zip(*LANDMARKS.values())
    axes.scatter(landmark_x, landmark_y, s=80, marker="^", color="green",
                 label="checkpoint / koniec poziomu")
    for name, position in LANDMARKS.items():
        axes.annotate(name, position, textcoords="offset points", xytext=(6, 6))

    axes.set_xlim(*LEVEL_X)
    # In the game y grows downwards, so the bigger value goes to the bottom.
    axes.set_ylim(LEVEL_Y[1], LEVEL_Y[0])
    # The same scale on both axes, so the level is not stretched.
    axes.set_aspect("equal")
    axes.set_xlabel("x [px]")
    axes.set_ylabel("y [px], oś w dół")
    axes.set_title(f"Miejsca śmierci graczy (liczba śmierci: {len(positions)})")
    axes.grid(alpha=0.3)
    axes.legend(loc="lower left")

    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150, bbox_inches="tight")


def main() -> None:
    positions = load_death_positions(get_engine())
    plot_death_map(positions, OUTPUT_FILE)
    print(f"Saved {len(positions)} deaths to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()