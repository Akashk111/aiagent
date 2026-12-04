"""SQL aggregation queries for MSME business analytics."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.cache import cache
from app.core.config import settings
from app.models import Lead, LeadStage, Order, OrderStatus, Payment, Product
from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    PaymentStatusBreakdownResponse,
    PaymentStatusSlice,
    SalesTrendPoint,
    SalesTrendResponse,
    TopProductItem,
    TopProductsResponse,
)

_REVENUE_STATUSES = (OrderStatus.PAID, OrderStatus.DELIVERED)
_ACTIVE_ORDER_STATUSES = (
    OrderStatus.CONFIRMED,
    OrderStatus.PAID,
    OrderStatus.DELIVERED,
)


def get_analytics_summary(
    db: Session,
    *,
    user_id: uuid.UUID,
) -> AnalyticsSummaryResponse:
    """Compute high-level KPIs scoped to user_id (cached 60s in Redis if available)."""
    cache_key = f"analytics:summary:{user_id}"
    cached = cache.get_json(cache_key)
    if cached is not None:
        return AnalyticsSummaryResponse.model_validate(cached)
    lead_stage_rows = db.execute(
        select(Lead.stage, func.count(Lead.id))
        .where(Lead.user_id == user_id)
        .group_by(Lead.stage)
    ).all()
    leads_by_stage = {stage.value: 0 for stage in LeadStage}
    for stage, count in lead_stage_rows:
        leads_by_stage[stage.value] = int(count)
    total_leads = sum(leads_by_stage.values())
    ordered_leads = leads_by_stage[LeadStage.ORDERED.value]
    conversion_rate = (
        (Decimal(ordered_leads) * Decimal("100") / Decimal(total_leads)).quantize(
            Decimal("0.01")
        )
        if total_leads > 0
        else Decimal("0.00")
    )

    total_active_products = int(
        db.scalar(
            select(func.count(Product.id)).where(
                Product.user_id == user_id,
                Product.is_active.is_(True),
            )
        )
        or 0
    )
    low_stock_products = int(
        db.scalar(
            select(func.count(Product.id)).where(
                Product.user_id == user_id,
                Product.is_active.is_(True),
                Product.stock_qty <= Product.reorder_level,
            )
        )
        or 0
    )

    total_orders = int(
        db.scalar(
            select(func.count(Order.id))
            .join(Lead, Order.lead_id == Lead.id)
            .where(Lead.user_id == user_id)
        )
        or 0
    )
    pending_approvals = int(
        db.scalar(
            select(func.count(Order.id))
            .join(Lead, Order.lead_id == Lead.id)
            .where(
                Lead.user_id == user_id,
                Order.status == OrderStatus.PENDING_APPROVAL,
            )
        )
        or 0
    )

    revenue_row = db.execute(
        select(
            func.coalesce(func.sum(Order.grand_total), 0),
            func.coalesce(func.sum(Order.total_gst), 0),
        )
        .join(Lead, Order.lead_id == Lead.id)
        .where(Lead.user_id == user_id, Order.status.in_(_REVENUE_STATUSES))
    ).one()
    total_revenue = Decimal(revenue_row[0]).quantize(Decimal("0.01"))
    total_gst = Decimal(revenue_row[1]).quantize(Decimal("0.01"))

    pending_receivables = Decimal(
        db.scalar(
            select(func.coalesce(func.sum(Order.grand_total), 0))
            .join(Lead, Order.lead_id == Lead.id)
            .where(Lead.user_id == user_id, Order.status == OrderStatus.CONFIRMED)
        )
        or 0
    ).quantize(Decimal("0.01"))

    summary = AnalyticsSummaryResponse(
        total_leads=total_leads,
        leads_by_stage=leads_by_stage,
        lead_conversion_rate_pct=conversion_rate,
        total_active_products=total_active_products,
        low_stock_products=low_stock_products,
        total_orders=total_orders,
        pending_approvals=pending_approvals,
        total_revenue=total_revenue,
        total_gst_collected=total_gst,
        pending_receivables=pending_receivables,
    )
    cache.set_json(
        cache_key,
        summary.model_dump(mode="json"),
        ttl=settings.analytics_cache_ttl,
    )
    return summary


def get_sales_trend(
    db: Session,
    *,
    user_id: uuid.UUID,
    days: int = 30,
) -> SalesTrendResponse:
    """Aggregate daily order counts, revenue, and GST over the past N days (cached 60s)."""
    cache_key = f"analytics:sales_trend:{user_id}:{days}"
    cached = cache.get_json(cache_key)
    if cached is not None:
        return SalesTrendResponse.model_validate(cached)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    day_col = func.date(Order.created_at)

    rows = db.execute(
        select(
            day_col.label("day"),
            func.count(Order.id),
            func.coalesce(func.sum(Order.grand_total), 0),
            func.coalesce(func.sum(Order.total_gst), 0),
        )
        .join(Lead, Order.lead_id == Lead.id)
        .where(
            Lead.user_id == user_id,
            Order.created_at >= since,
            Order.status.in_(_ACTIVE_ORDER_STATUSES),
        )
        .group_by(day_col)
        .order_by(day_col.asc())
    ).all()

    points = [
        SalesTrendPoint(
            date=row[0],
            order_count=int(row[1]),
            revenue=Decimal(row[2]).quantize(Decimal("0.01")),
            gst_collected=Decimal(row[3]).quantize(Decimal("0.01")),
        )
        for row in rows
    ]
    trend = SalesTrendResponse(days=days, points=points)
    cache.set_json(
        cache_key,
        trend.model_dump(mode="json"),
        ttl=settings.analytics_cache_ttl,
    )
    return trend


def get_top_products(
    db: Session,
    *,
    user_id: uuid.UUID,
    limit: int = 5,
) -> TopProductsResponse:
    """Rank top products by revenue across non-rejected orders."""
    units_col = func.coalesce(func.sum(Order.quantity), 0)
    rev_col = func.coalesce(func.sum(Order.grand_total), 0)

    rows = db.execute(
        select(
            Product.id,
            Product.name,
            Product.sku,
            units_col.label("units_sold"),
            rev_col.label("total_revenue"),
            Product.stock_qty,
        )
        .join(Order, Order.product_id == Product.id)
        .join(Lead, Order.lead_id == Lead.id)
        .where(
            Lead.user_id == user_id,
            Order.status != OrderStatus.REJECTED,
        )
        .group_by(Product.id, Product.name, Product.sku, Product.stock_qty)
        .order_by(rev_col.desc(), units_col.desc())
        .limit(limit)
    ).all()

    products = [
        TopProductItem(
            product_id=row[0],
            name=row[1],
            sku=row[2],
            units_sold=int(row[3]),
            total_revenue=Decimal(row[4]).quantize(Decimal("0.01")),
            current_stock_qty=int(row[5]),
        )
        for row in rows
    ]
    return TopProductsResponse(limit=limit, products=products)


def get_payment_status_breakdown(
    db: Session,
    *,
    user_id: uuid.UUID,
) -> PaymentStatusBreakdownResponse:
    """Aggregate payment counts and amounts by status and payment method."""
    status_rows = db.execute(
        select(
            Payment.status,
            func.count(Payment.id),
            func.coalesce(func.sum(Payment.amount), 0),
        )
        .join(Order, Payment.order_id == Order.id)
        .join(Lead, Order.lead_id == Lead.id)
        .where(Lead.user_id == user_id)
        .group_by(Payment.status)
    ).all()

    method_rows = db.execute(
        select(
            func.coalesce(Payment.method, "Unspecified"),
            func.count(Payment.id),
            func.coalesce(func.sum(Payment.amount), 0),
        )
        .join(Order, Payment.order_id == Order.id)
        .join(Lead, Order.lead_id == Lead.id)
        .where(Lead.user_id == user_id)
        .group_by(func.coalesce(Payment.method, "Unspecified"))
    ).all()

    by_status = [
        PaymentStatusSlice(
            key=row[0].value,
            count=int(row[1]),
            total_amount=Decimal(row[2]).quantize(Decimal("0.01")),
        )
        for row in status_rows
    ]
    by_method = [
        PaymentStatusSlice(
            key=str(row[0]),
            count=int(row[1]),
            total_amount=Decimal(row[2]).quantize(Decimal("0.01")),
        )
        for row in method_rows
    ]
    return PaymentStatusBreakdownResponse(by_status=by_status, by_method=by_method)

