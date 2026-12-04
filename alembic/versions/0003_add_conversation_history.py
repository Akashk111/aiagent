"""Add conversation_history table for WhatsApp messages and AI responses.

Revision ID: 0003_add_conversation_history
Revises: 0002_add_rejected_order_status
Create Date: 2026-12-04 12:52:00
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0003_add_conversation_history"
down_revision: Union[str, Sequence[str], None] = "0002_add_rejected_order_status"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

message_direction_enum = postgresql.ENUM(
    "inbound", "outbound",
    name="message_direction",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        message_direction_enum.create(bind, checkfirst=True)

    op.create_table(
        "conversation_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("leads.id", ondelete="SET NULL"), nullable=True),
        sa.Column("whatsapp_number", sa.String(length=32), nullable=False),
        sa.Column("direction", message_direction_enum, nullable=False),
        sa.Column("message_id", sa.String(length=128), nullable=True),
        sa.Column("message_type", sa.String(length=32), server_default=sa.text("'text'"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("raw_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("ai_intent", sa.String(length=64), nullable=True),
        sa.Column("ai_response", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("message_id", name="uq_conversation_history_message_id"),
    )
    op.create_index("ix_conversation_history_user_id", "conversation_history", ["user_id"])
    op.create_index("ix_conversation_history_lead_id", "conversation_history", ["lead_id"])
    op.create_index("ix_conversation_history_whatsapp_number", "conversation_history", ["whatsapp_number"])
    op.create_index("ix_conversation_history_created_at", "conversation_history", ["created_at"])
    op.create_index("ix_conv_history_user_number", "conversation_history", ["user_id", "whatsapp_number"])


def downgrade() -> None:
    op.drop_index("ix_conv_history_user_number", table_name="conversation_history")
    op.drop_index("ix_conversation_history_created_at", table_name="conversation_history")
    op.drop_index("ix_conversation_history_whatsapp_number", table_name="conversation_history")
    op.drop_index("ix_conversation_history_lead_id", table_name="conversation_history")
    op.drop_index("ix_conversation_history_user_id", table_name="conversation_history")
    op.drop_table("conversation_history")

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        message_direction_enum.drop(bind, checkfirst=True)

