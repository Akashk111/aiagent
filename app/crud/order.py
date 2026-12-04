"""CRUD operations and approval workflow for customer orders."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.crud.audit import paginate_query, record_audit_log, snapshot_fields
from app.crud.exceptions import (
    BusinessRuleError,
    ConflictError,
    EntityNotFoundError,
)
from app.crud.lead import get_lead
from app.crud.product import get_product
from app.models import AuditAction, Lead, LeadStage, Order, OrderStatus, Product
from app.schemas.order import OrderCreate

_ORDER_AUDIT_FIELDS = (
    "lead_id",
    "product_id",
    "quantity",
    "unit_price",
    "total_gst",
    "grand_total",
    "status",
    "approved_by",
    "approved_at",
)

ALLOWED_ORDER_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.DRAFT: {
        OrderStatus.PENDING_APPROVAL,
        OrderStatus.CONFIRMED,
        OrderStatus.REJECTED,
    },
    OrderStatus.PENDING_APPROVAL: {
        OrderStatus.CONFIRMED,
        OrderStatus.REJECTED,
    },
    OrderStatus.CONFIRMED: {
        OrderStatus.PAID,
        OrderStatus.DELIVERED,
        OrderStatus.REJECTED,
    },
    OrderStatus.PAID: {
        OrderStatus.DELIVERED,
    },
    OrderStatus.DELIVERED: set(),
    OrderStatus.REJECTED: set(),
}


def list_orders(
    db: Session,
    *,
    user_id: uuid.UUID,
    status: OrderStatus | None = None,
    lead_id: uuid.UUID | None = None,
    product_id: uuid.UUID | None = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Order], int]:
    """List orders belonging to user_id with eager-loaded lead, product, and payments."""
    stmt = (
        select(Order)
        .join(Lead, Order.lead_id == Lead.id)
        .where(Lead.user_id == user_id)
        .options(
            joinedload(Order.lead),
            joinedload(Order.product),
            selectinload(Order.payments),
        )
    )
    if status is not None:
        stmt = stmt.where(Order.status == status)
    if lead_id is not None:
        stmt = stmt.where(Order.lead_id == lead_id)
    if product_id is not None:
        stmt = stmt.where(Order.product_id == product_id)

    stmt = stmt.order_by(Order.created_at.desc())
    return paginate_query(db, stmt, skip=skip, limit=limit)


def list_pending_approvals(
    db: Session,
    *,
    user_id: uuid.UUID,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[tuple[Order, Lead, Product]], int]:
    """List pending_approval orders joined with their Lead and Product."""
    base_stmt = (
        select(Order, Lead, Product)
        .join(Lead, Order.lead_id == Lead.id)
        .join(Product, Order.product_id == Product.id)
        .where(
            Lead.user_id == user_id,
            Order.status == OrderStatus.PENDING_APPROVAL,
        )
    )
    count_stmt = select(func.count()).select_from(base_stmt.subquery())
    total = int(db.scalar(count_stmt) or 0)
    rows = list(
        db.execute(
            base_stmt.order_by(Order.created_at.asc()).offset(skip).limit(limit)
        ).all()
    )
    return [(row[0], row[1], row[2]) for row in rows], total


def get_order(db: Session, *, user_id: uuid.UUID, order_id: uuid.UUID) -> Order:
    """Fetch an order owned by user_id with eager-loaded lead, product, and payments."""
    order = db.scalar(
        select(Order)
        .join(Lead, Order.lead_id == Lead.id)
        .where(Order.id == order_id, Lead.user_id == user_id)
        .options(
            joinedload(Order.lead),
            joinedload(Order.product),
            selectinload(Order.payments),
        )
    )
    if order is None:
        raise EntityNotFoundError("Order not found.")
    return order


def create_order(
    db: Session,
    *,
    user_id: uuid.UUID,
    order_in: OrderCreate,
) -> Order:
    """Create an order after validating lead/product ownership, activity, and stock."""
    get_lead(db, user_id=user_id, lead_id=order_in.lead_id)
    product = get_product(db, user_id=user_id, product_id=order_in.product_id)

    if not product.is_active:
        raise BusinessRuleError("Cannot place an order for an inactive product.")
    if product.stock_qty < order_in.quantity:
        raise ConflictError(
            f"Insufficient stock for '{product.name}': available {product.stock_qty}, requested {order_in.quantity}."
        )

    unit_price = (
        order_in.unit_price if order_in.unit_price is not None else product.sale_price
    ).quantize(Decimal("0.01"))
    subtotal = (unit_price * order_in.quantity).quantize(Decimal("0.01"))

    if order_in.total_gst is not None:
        total_gst = order_in.total_gst.quantize(Decimal("0.01"))
    else:
        total_gst = (subtotal * order_in.gst_rate / Decimal("100")).quantize(
            Decimal("0.01")
        )
    grand_total = (subtotal + total_gst).quantize(Decimal("0.01"))

    order = Order(
        lead_id=order_in.lead_id,
        product_id=order_in.product_id,
        quantity=order_in.quantity,
        unit_price=unit_price,
        total_gst=total_gst,
        grand_total=grand_total,
        status=order_in.status,
    )
    db.add(order)
    db.flush()

    record_audit_log(
        db,
        table_name="orders",
        record_id=order.id,
        action=AuditAction.CREATE,
        changed_by=user_id,
        new_value=snapshot_fields(order, _ORDER_AUDIT_FIELDS),
    )
    db.commit()
    db.refresh(order)
    return order


def approve_order(db: Session, *, user_id: uuid.UUID, order_id: uuid.UUID) -> Order:
    """Approve a draft/pending order, deducting inventory atomically."""
    order = get_order(db, user_id=user_id, order_id=order_id)
    if order.status not in {OrderStatus.DRAFT, OrderStatus.PENDING_APPROVAL}:
        raise ConflictError(
            f"Order in '{order.status.value}' status cannot be approved."
        )

    product = db.scalar(
        select(Product).where(Product.id == order.product_id).with_for_update()
    )
    if product is None:
        raise EntityNotFoundError("Product not found.")
    if product.stock_qty < order.quantity:
        raise ConflictError(
            f"Insufficient stock to approve order: available {product.stock_qty}, required {order.quantity}."
        )

    old_value = {
        "status": order.status,
        "approved_by": order.approved_by,
        "approved_at": order.approved_at,
    }

    product.stock_qty -= order.quantity
    order.status = OrderStatus.CONFIRMED
    order.approved_by = user_id
    order.approved_at = datetime.now(timezone.utc)

    lead = get_lead(db, user_id=user_id, lead_id=order.lead_id)
    if lead.stage in {LeadStage.NEW, LeadStage.QUOTED}:
        lead.stage = LeadStage.ORDERED

    record_audit_log(
        db,
        table_name="orders",
        record_id=order.id,
        action=AuditAction.UPDATE,
        changed_by=user_id,
        old_value=old_value,
        new_value={
            "status": order.status,
            "approved_by": order.approved_by,
            "approved_at": order.approved_at,
        },
    )
    db.commit()
    db.refresh(order)
    return order


def reject_order(
    db: Session,
    *,
    user_id: uuid.UUID,
    order_id: uuid.UUID,
    reason: str | None = None,
) -> Order:
    """Reject an unfulfilled order, restoring stock if it was confirmed."""
    order = get_order(db, user_id=user_id, order_id=order_id)
    if order.status not in {
        OrderStatus.DRAFT,
        OrderStatus.PENDING_APPROVAL,
        OrderStatus.CONFIRMED,
    }:
        raise ConflictError(
            f"Order in '{order.status.value}' status cannot be rejected."
        )

    old_value = {"status": order.status}

    if order.status == OrderStatus.CONFIRMED:
        product = db.scalar(
            select(Product).where(Product.id == order.product_id).with_for_update()
        )
        if product is not None:
            product.stock_qty += order.quantity

    order.status = OrderStatus.REJECTED

    new_value: dict[str, object] = {"status": order.status}
    if reason and reason.strip():
        new_value["reason"] = reason.strip()

    record_audit_log(
        db,
        table_name="orders",
        record_id=order.id,
        action=AuditAction.UPDATE,
        changed_by=user_id,
        old_value=old_value,
        new_value=new_value,
    )
    db.commit()
    db.refresh(order)
    return order


def update_order_status(
    db: Session,
    *,
    user_id: uuid.UUID,
    order_id: uuid.UUID,
    new_status: OrderStatus,
) -> Order:
    """Transition an order to a validated next status."""
    order = get_order(db, user_id=user_id, order_id=order_id)
    if order.status == new_status:
        return order

    allowed = ALLOWED_ORDER_TRANSITIONS.get(order.status, set())
    if new_status not in allowed:
        allowed_labels = ", ".join(sorted(s.value for s in allowed)) or "none"
        raise ConflictError(
            f"Invalid status transition from '{order.status.value}' to '{new_status.value}'. Allowed: {allowed_labels}."
        )

    if new_status == OrderStatus.CONFIRMED:
        return approve_order(db, user_id=user_id, order_id=order_id)
    if new_status == OrderStatus.REJECTED:
        return reject_order(db, user_id=user_id, order_id=order_id)

    old_value = {"status": order.status}
    order.status = new_status

    record_audit_log(
        db,
        table_name="orders",
        record_id=order.id,
        action=AuditAction.UPDATE,
        changed_by=user_id,
        old_value=old_value,
        new_value={"status": order.status},
    )
    db.commit()
    db.refresh(order)
    return order

