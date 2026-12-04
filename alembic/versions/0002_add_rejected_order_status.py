"""Add rejected value to order_status enum.

Revision ID: 0002_add_rejected_order_status
Revises: 0001_initial_schema
Create Date: 2026-12-04 12:48:00
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op

revision: str = "0002_add_rejected_order_status"
down_revision: Union[str, Sequence[str], None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    if op.get_bind().dialect.name == "postgresql":
        with op.get_context().autocommit_block():
            op.execute("ALTER TYPE order_status ADD VALUE IF NOT EXISTS 'rejected'")


def downgrade() -> None:
    # PostgreSQL does not support dropping an individual enum value directly.
    pass

