"""Run the ETL from the command line (D42):

    python -m telemetry_pipeline.etl

Locally the database has to be running (docker compose up -d) and .env has to be
in the current directory, as for the API. Only row counts are printed, never
player data.
"""

from telemetry_pipeline.db import get_engine
from telemetry_pipeline.etl.runner import run_etl


def main() -> None:
    counts = run_etl(get_engine())
    for table, rows in counts.items():
        print(f"analytics.{table}: {rows} rows")


if __name__ == "__main__":
    main()