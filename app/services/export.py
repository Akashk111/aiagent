"""CSV export generators for inventory and orders."""

from __future__ import annotations

import csv
import io
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Lead, Order, OrderStatus, Product


def export_inventory_csv(
    db: Session,
    *,
    user_id: uuid.UUID,
    low_stock: bool | None = None,
    is_active: bool | None = None,
) -> str:
    """Render the user's product inventory as a CSV string."""
    stmt = select(Product).where(Product.user_id == user_id)
    if low_stock is True:
        stmt = stmt.where(Product.stock_qty <= Product.reorder_level)
    elif low_stock is False:
        stmt = stmt.where(Product.stock_qty > Product.reorder_level)
    if is_active is not None:
        stmt = stmt.where(Product.is_active == is_active)

    products = db.scalars(stmt.order_by(Product.name.asc(), Product.sku.asc())).all()

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "id",
            "name",
            "sku",
            "hsn_code",
            "cost_price",
            "sale_price",
            "stock_qty",
            "reorder_level",
            "is_low_stock",
            "is_active",
        ]
    )
    for p in products:
        writer.writerow(
            [
                str(p.id),
                p.name,
                p.sku,
                p.hsn_code,
                f"{p.cost_price:.2f}",
                f"{p.sale_price:.2f}",
                p.stock_qty,
                p.reorder_level,
                p.stock_qty <= p.reorder_level,
                p.is_active,
            ]
        )
    return buffer.getvalue()


def export_orders_csv(
    db: Session,
    *,
    user_id: uuid.UUID,
    status: OrderStatus | None = None,
    from_date: datetime | None = None,
    to_date: datetime | None = None,
) -> str:
    """Render the user's orders joined with lead and product info as a CSV string."""
    stmt = (
        select(Order, Lead, Product)
        .join(Lead, Order.lead_id == Lead.id)
        .join(Product, Order.product_id == Product.id)
        .where(Lead.user_id == user_id)
    )
    if status is not None:
        stmt = stmt.where(Order.status == status)
    if from_date is not None:
        stmt = stmt.where(Order.created_at >= from_date)
    if to_date is not None:
        stmt = stmt.where(Order.created_at <= to_date)

    rows = db.execute(stmt.order_by(Order.created_at.desc())).all()

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "order_id",
            "created_at",
            "status",
            "customer_name",
            "whatsapp_number",
            "product_name",
            "sku",
            "hsn_code",
            "quantity",
            "unit_price",
            "total_gst",
            "grand_total",
            "approved_at",
        ]
    )
    for order, lead, product in rows:
        writer.writerow(
            [
                str(order.id),
                order.created_at.isoformat(),
                order.status.value,
                lead.customer_name,
                lead.whatsapp_number,
                product.name,
                product.sku,
                product.hsn_code,
                order.quantity,
                f"{order.unit_price:.2f}",
                f"{order.total_gst:.2f}",
                f"{order.grand_total:.2f}",
                order.approved_at.isoformat() if order.approved_at else "",
            ]
        )
    return buffer.getvalue()

