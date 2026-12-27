"""Runs the ETL: recomputes the result tables in the analytics schema (D42).

Every run drops the result tables, creates them again and fills them from the
whole raw_events table. All SQL files run in one transaction: if any of them
fails, nothing is changed and the results of the previous run stay in place.
"""

from pathlib import Path

from sqlalchemy import Connection, Engine, text

# The SQL files lie next to this module, so they are copied into the Docker
# image together with the rest of the telemetry_pipeline package.
SQL_DIR = Path(__file__).parent / "sql"

# The files run in this order: a later step may read the tables built by an
# earlier one (e.g. players will use sessions and player_segments).
STEPS = (
    "schema.sql",
    "deaths.sql",
    "sessions.sql",
    "player_segments.sql",
    "players.sql",
)

# Result tables whose row counts are reported at the end of a run.
RESULT_TABLES = (
    "deaths",
    "sessions",
    "player_segments",
    "players",
)


def run_etl(engine: Engine) -> dict[str, int]:
    """Recompute all result tables and return the number of rows in each one."""
    # begin() opens one transaction for the whole run. It is committed when the
    # "with" block ends normally and rolled back if an exception leaves it.
    with engine.begin() as connection:
        for step in STEPS:
            run_sql_file(connection, SQL_DIR / step)
        return {table: count_rows(connection, table) for table in RESULT_TABLES}


def run_sql_file(connection: Connection, path: Path) -> None:
    """Run all statements of one SQL file.

    exec_driver_sql passes the text to the database driver unchanged, so one call
    can hold several statements separated by semicolons. The files have no
    parameters: they are fixed SQL kept in the repository.
    """
    connection.exec_driver_sql(path.read_text(encoding="utf-8"))


def count_rows(connection: Connection, table: str) -> int:
    """Number of rows in one result table of the analytics schema."""
    # The table name comes only from RESULT_TABLES above, never from outside,
    # so putting it into the SQL text is safe.
    return connection.execute(text(f"SELECT count(*) FROM analytics.{table}")).scalar_one()