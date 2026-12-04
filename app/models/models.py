"""SQLAlchemy ORM models for the MSME AI Operations Copilot."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    inspect as sa_inspect,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class LeadStage(str, enum.Enum):
    """Sales funnel stage for a WhatsApp customer lead."""

    NEW = "new"
    QUOTED = "quoted"
    ORDERED = "ordered"
    LOST = "lost"


class OrderStatus(str, enum.Enum):
    """Lifecycle status for a customer order."""

    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    CONFIRMED = "confirmed"
    PAID = "paid"
    DELIVERED = "delivered"
    REJECTED = "rejected"


class PaymentStatus(str, enum.Enum):
    """Razorpay payment status for an order."""

    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


class AuditAction(str, enum.Enum):
    """Mutation action captured in audit_logs."""

    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"


class MessageDirection(str, enum.Enum):
    """Direction of a WhatsApp conversation message."""

    INBOUND = "inbound"
    OUTBOUND = "outbound"


def _pg_enum(enum_cls: type[enum.Enum], name: str) -> SQLEnum:
    """Create a PostgreSQL-backed Enum storing lowercase string values."""
    return SQLEnum(
        enum_cls,
        name=name,
        values_callable=lambda members: [m.value for m in members],
        validate_strings=True,
    )


class User(Base):
    """MSME business owner / operator registered via WhatsApp."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    whatsapp_id: Mapped[str] = mapped_column(
        String(32),
        unique=True,
        index=True,
        nullable=False,
    )
    business_name: Mapped[str] = mapped_column(String(255), nullable=False)
    locale: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
        default="hi",
        server_default=text("'hi'"),
    )
    password_hash: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    leads: Mapped[list[Lead]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    products: Mapped[list[Product]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    approved_orders: Mapped[list[Order]] = relationship(
        back_populates="approver",
        foreign_keys="Order.approved_by",
    )
    audit_logs: Mapped[list[AuditLog]] = relationship(
        back_populates="actor",
        foreign_keys="AuditLog.changed_by",
    )


class Lead(Base):
    """Prospective or returning buyer interacting over WhatsApp."""

    __tablename__ = "leads"
    __table_args__ = (
        Index("ix_leads_user_stage", "user_id", "stage"),
        Index("ix_leads_user_whatsapp_number", "user_id", "whatsapp_number"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    whatsapp_number: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        index=True,
    )
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    product_interest: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        default="",
        server_default=text("''"),
    )
    stage: Mapped[LeadStage] = mapped_column(
        _pg_enum(LeadStage, "lead_stage"),
        nullable=False,
        default=LeadStage.NEW,
        server_default=text("'new'"),
        index=True,
    )
    last_contact_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    user: Mapped[User] = relationship(back_populates="leads")
    orders: Mapped[list[Order]] = relationship(back_populates="lead")


class Product(Base):
    """Catalog item with GST HSN code and inventory thresholds."""

    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("user_id", "sku", name="uq_products_user_sku"),
        CheckConstraint("cost_price >= 0", name="ck_products_cost_price_nonneg"),
        CheckConstraint("sale_price >= 0", name="ck_products_sale_price_nonneg"),
        CheckConstraint("stock_qty >= 0", name="ck_products_stock_qty_nonneg"),
        CheckConstraint("reorder_level >= 0", name="ck_products_reorder_level_nonneg"),
        Index("ix_products_user_stock", "user_id", "stock_qty"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    sku: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    hsn_code: Mapped[str] = mapped_column(String(16), nullable=False)
    cost_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    sale_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    stock_qty: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
        index=True,
    )
    reorder_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=10,
        server_default=text("10"),
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    user: Mapped[User] = relationship(back_populates="products")
    orders: Mapped[list[Order]] = relationship(back_populates="product")


class Order(Base):
    """Customer order linked to a lead and product with GST totals."""

    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_orders_quantity_positive"),
        CheckConstraint("unit_price >= 0", name="ck_orders_unit_price_nonneg"),
        CheckConstraint("total_gst >= 0", name="ck_orders_total_gst_nonneg"),
        CheckConstraint("grand_total >= 0", name="ck_orders_grand_total_nonneg"),
        Index("ix_orders_status_created_at", "status", "created_at"),
        Index("ix_orders_lead_status", "lead_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    lead_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("leads.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_gst: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00"),
    )
    grand_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(
        _pg_enum(OrderStatus, "order_status"),
        nullable=False,
        default=OrderStatus.DRAFT,
        server_default=text("'draft'"),
        index=True,
    )
    approved_by: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    lead: Mapped[Lead] = relationship(back_populates="orders")
    product: Mapped[Product] = relationship(back_populates="orders")
    approver: Mapped[User | None] = relationship(
        back_populates="approved_orders",
        foreign_keys=[approved_by],
    )
    payments: Mapped[list[Payment]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
    )

    @property
    def customer_name(self) -> str | None:
        """Return lead.customer_name only when already eager-loaded."""
        if "lead" in sa_inspect(self).unloaded:
            return None
        return self.lead.customer_name if self.lead else None

    @property
    def product_name(self) -> str | None:
        """Return product.name only when already eager-loaded."""
        if "product" in sa_inspect(self).unloaded:
            return None
        return self.product.name if self.product else None

    @property
    def product_sku(self) -> str | None:
        """Return product.sku only when already eager-loaded."""
        if "product" in sa_inspect(self).unloaded:
            return None
        return self.product.sku if self.product else None


class Payment(Base):
    """Razorpay payment record associated with an order."""

    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_payments_amount_positive"),
        CheckConstraint(
            "method IS NULL OR method IN ('UPI', 'Card', 'Netbanking')",
            name="ck_payments_method_allowed",
        ),
        Index("ix_payments_order_status", "order_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    order_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    razorpay_order_id: Mapped[str] = mapped_column(
        String(128),
        unique=True,
        index=True,
        nullable=False,
    )
    razorpay_payment_id: Mapped[str | None] = mapped_column(
        String(128),
        unique=True,
        nullable=True,
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        _pg_enum(PaymentStatus, "payment_status"),
        nullable=False,
        default=PaymentStatus.PENDING,
        server_default=text("'pending'"),
        index=True,
    )
    paid_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    method: Mapped[str | None] = mapped_column(String(32), nullable=True)

    order: Mapped[Order] = relationship(back_populates="payments")


class AuditLog(Base):
    """Immutable change trail for compliance and operational debugging."""

    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_table_record", "table_name", "record_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    table_name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    record_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    action: Mapped[AuditAction] = mapped_column(
        _pg_enum(AuditAction, "audit_action"),
        nullable=False,
    )
    old_value: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    new_value: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    changed_by: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )

    actor: Mapped[User] = relationship(
        back_populates="audit_logs",
        foreign_keys=[changed_by],
    )


class ConversationHistory(Base):
    """WhatsApp message and AI copilot response history."""

    __tablename__ = "conversation_history"
    __table_args__ = (
        Index("ix_conv_history_user_number", "user_id", "whatsapp_number"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    lead_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("leads.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    whatsapp_number: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        index=True,
    )
    direction: Mapped[MessageDirection] = mapped_column(
        _pg_enum(MessageDirection, "message_direction"),
        nullable=False,
    )
    message_id: Mapped[str | None] = mapped_column(
        String(128),
        unique=True,
        nullable=True,
    )
    message_type: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="text",
        server_default=text("'text'"),
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    raw_payload: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    ai_intent: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ai_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )

