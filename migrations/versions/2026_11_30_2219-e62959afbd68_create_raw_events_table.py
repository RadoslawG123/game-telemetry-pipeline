"""create raw_events table

Revision ID: e62959afbd68
Revises: 
Create Date: 2026-11-30 22:19:55.698277

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e62959afbd68'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the raw_events table: one row per event accepted by the API."""
    # Content rules (known event types, field lengths, payload fields) are checked
    # by the Pydantic models before insert, so the table itself only enforces
    # column types, NOT NULL and a unique event_id (D27).
    op.execute(
        """
        CREATE TABLE raw_events (
            -- Envelope fields, the same for every event type (D18).
            event_id       uuid        PRIMARY KEY,
            event_type     text        NOT NULL,
            schema_version integer     NOT NULL,
            player_id      uuid        NOT NULL,
            session_id     uuid        NOT NULL,
            -- When the event happened, by the player's clock.
            occurred_at    timestamptz NOT NULL,
            -- When the event was stored, by the database clock.
            received_at    timestamptz NOT NULL DEFAULT now(),
            game_version   text        NOT NULL,
            -- Fields specific to the event type, as defined by its model in events.py.
            payload        jsonb       NOT NULL
        )
        """
    )


def downgrade() -> None:
    """Drop the raw_events table, together with all events stored in it."""
    op.execute("DROP TABLE raw_events")
