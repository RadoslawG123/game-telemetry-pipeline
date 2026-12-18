"""Storing accepted events in the raw_events table (D27).

The API validates an event with the Pydantic models first (D18); this module only
turns the event into a table row and inserts it. SQL is written by hand (D24).
"""

from typing import Any

from sqlalchemy import Connection, text

from telemetry_pipeline.events import Event

# Envelope fields (D18) stored in their own columns of raw_events (D27).
# Every other field of an event goes to the payload column.
# Written out to match the INSERT below; test_storage.py checks that this list
# stays in sync with EventBase, so a new envelope field cannot be missed.
ENVELOPE_COLUMNS = (
    "event_id",
    "event_type",
    "schema_version",
    "player_id",
    "session_id",
    "seq",
    "occurred_at",
    "game_version",
)

# ":name" marks a parameter: its value is sent to the database separately from
# the SQL text, which protects against SQL injection (D24).
# received_at is not listed: the database fills it in (DEFAULT now()).
INSERT_EVENT = text(
    """
    INSERT INTO raw_events (
        event_id, event_type, schema_version, player_id, session_id, seq,
        occurred_at, game_version, payload
    )
    VALUES (
        :event_id, :event_type, :schema_version, :player_id, :session_id, :seq,
        :occurred_at, :game_version, CAST(:payload AS jsonb)
    )
    ON CONFLICT (event_id) DO NOTHING
    """
)


def event_to_row(event: Event) -> dict[str, Any]:
    """Split a validated event into the values of one raw_events row.

    Envelope fields are copied as they are (UUID, datetime, int, str). The fields
    specific to the event type are written as a JSON string for the payload
    column, e.g. '{"x":1750.0,"y":-700.0}' for player_died.
    """
    row = {column: getattr(event, column) for column in ENVELOPE_COLUMNS}
    row["payload"] = event.model_dump_json(exclude=set(ENVELOPE_COLUMNS))
    return row


def insert_event(connection: Connection, event: Event) -> bool:
    """Insert one event. Return True if it was stored, False if it was a duplicate.

    A duplicate is an event whose event_id is already in the table, e.g. because
    the game sent it again after a lost response. ON CONFLICT DO NOTHING skips it,
    so the database reports 0 inserted rows instead of 1 (D27).

    The caller owns the transaction: it decides when to commit or roll back.
    """
    result = connection.execute(INSERT_EVENT, event_to_row(event))
    return result.rowcount == 1