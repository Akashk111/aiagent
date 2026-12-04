"""Add performance indexes across leads, products, orders, and payments.

Revision ID: 0004_add_performance_indexes
Revises: 0003_add_conversation_history
Create Date: 2026-12-04 17:44:00
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op

revision: str = "0004_add_performance_indexes"
down_revision: Union[str, Sequence[str], None] = "0003_add_conversation_history"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index("ix_leads_stage", "leads", ["stage"], if_not_exists=True)
    op.create_index("ix_products_stock_qty", "products", ["stock_qty"], if_not_exists=True)
    op.create_index("ix_products_user_stock", "products", ["user_id", "stock_qty"], if_not_exists=True)
    op.create_index("ix_orders_status", "orders", ["status"], if_not_exists=True)
    op.create_index("ix_orders_lead_status", "orders", ["lead_id", "status"], if_not_exists=True)
    op.create_index("ix_payments_status", "payments", ["status"], if_not_exists=True)
    op.create_index("ix_payments_order_status", "payments", ["order_id", "status"], if_not_exists=True)


def downgrade() -> None:
    op.drop_index("ix_payments_order_status", table_name="payments", if_exists=True)
    op.drop_index("ix_payments_status", table_name="payments", if_exists=True)
    op.drop_index("ix_orders_lead_status", table_name="orders", if_exists=True)
    op.drop_index("ix_orders_status", table_name="orders", if_exists=True)
    op.drop_index("ix_products_user_stock", table_name="products", if_exists=True)
    op.drop_index("ix_products_stock_qty", table_name="products", if_exists=True)
    op.drop_index("ix_leads_stage", table_name="leads", if_exists=True)

