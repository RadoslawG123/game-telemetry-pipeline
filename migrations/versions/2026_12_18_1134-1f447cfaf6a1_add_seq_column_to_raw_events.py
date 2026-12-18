"""add seq column to raw_events

Revision ID: 1f447cfaf6a1
Revises: e62959afbd68
Create Date: 2026-12-18 11:34:00.887070

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '1f447cfaf6a1'
down_revision: Union[str, Sequence[str], None] = 'e62959afbd68'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add seq: the number of the event in its session (D32)."""
    # Rows stored before D32 (local development data only) get seq = 0, which
    # means "no number": real numbers start at 1. The default is dropped right
    # after, so every new row has to provide its own seq, like the other
    # envelope columns (NOT NULL, no default, D27).
    op.execute("ALTER TABLE raw_events ADD COLUMN seq integer NOT NULL DEFAULT 0")
    op.execute("ALTER TABLE raw_events ALTER COLUMN seq DROP DEFAULT")


def downgrade() -> None:
    """Remove the seq column together with the stored numbers."""
    op.execute("ALTER TABLE raw_events DROP COLUMN seq")
