"""Initial schema for MSME AI Operations Copilot.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-04 12:41:00
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

lead_stage_enum = postgresql.ENUM(
    "new", "quoted", "ordered", "lost",
    name="lead_stage",
    create_type=False,
)
order_status_enum = postgresql.ENUM(
    "draft", "pending_approval", "confirmed", "paid", "delivered",
    name="order_status",
    create_type=False,
)
payment_status_enum = postgresql.ENUM(
    "pending", "paid", "failed", "refunded",
    name="payment_status",
    create_type=False,
)
audit_action_enum = postgresql.ENUM(
    "create", "update", "delete",
    name="audit_action",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        lead_stage_enum.create(bind, checkfirst=True)
        order_status_enum.create(bind, checkfirst=True)
        payment_status_enum.create(bind, checkfirst=True)
        audit_action_enum.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("whatsapp_id", sa.String(length=32), nullable=False),
        sa.Column("business_name", sa.String(length=255), nullable=False),
        sa.Column("locale", sa.String(length=16), server_default=sa.text("'hi'"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("whatsapp_id", name="uq_users_whatsapp_id"),
    )
    op.create_index("ix_users_whatsapp_id", "users", ["whatsapp_id"], unique=True)

    op.create_table(
        "leads",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("whatsapp_number", sa.String(length=32), nullable=False),
        sa.Column("customer_name", sa.String(length=255), nullable=False),
        sa.Column("product_interest", sa.String(length=500), server_default=sa.text("''"), nullable=False),
        sa.Column("stage", lead_stage_enum, server_default=sa.text("'new'"), nullable=False),
        sa.Column("last_contact_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_leads_user_id", "leads", ["user_id"])
    op.create_index("ix_leads_whatsapp_number", "leads", ["whatsapp_number"])
    op.create_index("ix_leads_user_stage", "leads", ["user_id", "stage"])
    op.create_index("ix_leads_user_whatsapp_number", "leads", ["user_id", "whatsapp_number"])

    op.create_table(
        "products",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("sku", sa.String(length=64), nullable=False),
        sa.Column("hsn_code", sa.String(length=16), nullable=False),
        sa.Column("cost_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("sale_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("stock_qty", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("reorder_level", sa.Integer(), server_default=sa.text("10"), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.UniqueConstraint("user_id", "sku", name="uq_products_user_sku"),
        sa.CheckConstraint("cost_price >= 0", name="ck_products_cost_price_nonneg"),
        sa.CheckConstraint("sale_price >= 0", name="ck_products_sale_price_nonneg"),
        sa.CheckConstraint("stock_qty >= 0", name="ck_products_stock_qty_nonneg"),
        sa.CheckConstraint("reorder_level >= 0", name="ck_products_reorder_level_nonneg"),
    )
    op.create_index("ix_products_user_id", "products", ["user_id"])
    op.create_index("ix_products_sku", "products", ["sku"])

    op.create_table(
        "orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("leads.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("products.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("total_gst", sa.Numeric(12, 2), server_default=sa.text("0.00"), nullable=False),
        sa.Column("grand_total", sa.Numeric(12, 2), nullable=False),
        sa.Column("status", order_status_enum, server_default=sa.text("'draft'"), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_orders_quantity_positive"),
        sa.CheckConstraint("unit_price >= 0", name="ck_orders_unit_price_nonneg"),
        sa.CheckConstraint("total_gst >= 0", name="ck_orders_total_gst_nonneg"),
        sa.CheckConstraint("grand_total >= 0", name="ck_orders_grand_total_nonneg"),
    )
    op.create_index("ix_orders_lead_id", "orders", ["lead_id"])
    op.create_index("ix_orders_product_id", "orders", ["product_id"])
    op.create_index("ix_orders_approved_by", "orders", ["approved_by"])
    op.create_index("ix_orders_status_created_at", "orders", ["status", "created_at"])

    op.create_table(
        "payments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("orders.id", ondelete="CASCADE"), nullable=False),
        sa.Column("razorpay_order_id", sa.String(length=128), nullable=False),
        sa.Column("razorpay_payment_id", sa.String(length=128), nullable=True),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("status", payment_status_enum, server_default=sa.text("'pending'"), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("method", sa.String(length=32), nullable=True),
        sa.UniqueConstraint("razorpay_order_id", name="uq_payments_razorpay_order_id"),
        sa.UniqueConstraint("razorpay_payment_id", name="uq_payments_razorpay_payment_id"),
        sa.CheckConstraint("amount > 0", name="ck_payments_amount_positive"),
        sa.CheckConstraint(
            "method IS NULL OR method IN ('UPI', 'Card', 'Netbanking')",
            name="ck_payments_method_allowed",
        ),
    )
    op.create_index("ix_payments_order_id", "payments", ["order_id"])
    op.create_index("ix_payments_razorpay_order_id", "payments", ["razorpay_order_id"], unique=True)

    op.create_table(
        "audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("table_name", sa.String(length=64), nullable=False),
        sa.Column("record_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action", audit_action_enum, nullable=False),
        sa.Column("old_value", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("new_value", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("changed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_audit_logs_table_name", "audit_logs", ["table_name"])
    op.create_index("ix_audit_logs_record_id", "audit_logs", ["record_id"])
    op.create_index("ix_audit_logs_changed_by", "audit_logs", ["changed_by"])
    op.create_index("ix_audit_logs_changed_at", "audit_logs", ["changed_at"])
    op.create_index("ix_audit_logs_table_record", "audit_logs", ["table_name", "record_id"])


def downgrade() -> None:
    op.drop_index("ix_audit_logs_table_record", table_name="audit_logs")
    op.drop_index("ix_audit_logs_changed_at", table_name="audit_logs")
    op.drop_index("ix_audit_logs_changed_by", table_name="audit_logs")
    op.drop_index("ix_audit_logs_record_id", table_name="audit_logs")
    op.drop_index("ix_audit_logs_table_name", table_name="audit_logs")
    op.drop_table("audit_logs")

    op.drop_index("ix_payments_razorpay_order_id", table_name="payments")
    op.drop_index("ix_payments_order_id", table_name="payments")
    op.drop_table("payments")

    op.drop_index("ix_orders_status_created_at", table_name="orders")
    op.drop_index("ix_orders_approved_by", table_name="orders")
    op.drop_index("ix_orders_product_id", table_name="orders")
    op.drop_index("ix_orders_lead_id", table_name="orders")
    op.drop_table("orders")

    op.drop_index("ix_products_sku", table_name="products")
    op.drop_index("ix_products_user_id", table_name="products")
    op.drop_table("products")

    op.drop_index("ix_leads_user_whatsapp_number", table_name="leads")
    op.drop_index("ix_leads_user_stage", table_name="leads")
    op.drop_index("ix_leads_whatsapp_number", table_name="leads")
    op.drop_index("ix_leads_user_id", table_name="leads")
    op.drop_table("leads")

    op.drop_index("ix_users_whatsapp_id", table_name="users")
    op.drop_table("users")

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        audit_action_enum.drop(bind, checkfirst=True)
        payment_status_enum.drop(bind, checkfirst=True)
        order_status_enum.drop(bind, checkfirst=True)
        lead_stage_enum.drop(bind, checkfirst=True)

