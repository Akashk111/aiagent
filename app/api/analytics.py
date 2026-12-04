"""Business analytics API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_auth
from app.models import User
from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    PaymentStatusBreakdownResponse,
    SalesTrendResponse,
    TopProductsResponse,
)
from app.services.analytics import (
    get_analytics_summary,
    get_payment_status_breakdown,
    get_sales_trend,
    get_top_products,
)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get(
    "/summary",
    response_model=AnalyticsSummaryResponse,
    summary="Get business KPI summary",
    description="Return aggregated lead funnel counts, conversion rate, active/low-stock products, order counts, revenue, GST collected, and pending receivables.",
)
@require_auth
def analytics_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalyticsSummaryResponse:
    return get_analytics_summary(db, user_id=current_user.id)


@router.get(
    "/sales-trend",
    response_model=SalesTrendResponse,
    summary="Get daily sales trend",
    description="Return daily aggregated order count, revenue, and GST collected over the trailing N days.",
)
@require_auth
def analytics_sales_trend(
    days: int = Query(default=30, ge=1, le=365, description="Lookback window in days."),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SalesTrendResponse:
    return get_sales_trend(db, user_id=current_user.id, days=days)


@router.get(
    "/top-products",
    response_model=TopProductsResponse,
    summary="Get top-selling products",
    description="Return top products ranked by total revenue and units sold across non-rejected orders.",
)
@require_auth
def analytics_top_products(
    limit: int = Query(default=5, ge=1, le=50, description="Maximum number of products to return."),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TopProductsResponse:
    return get_top_products(db, user_id=current_user.id, limit=limit)


@router.get(
    "/payment-status",
    response_model=PaymentStatusBreakdownResponse,
    summary="Get payment status breakdown",
    description="Return payment counts and total amounts grouped by payment status and payment method.",
)
@require_auth
def analytics_payment_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaymentStatusBreakdownResponse:
    return get_payment_status_breakdown(db, user_id=current_user.id)

