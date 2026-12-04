"""Pydantic schemas for business analytics endpoints."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class AnalyticsSummaryResponse(BaseModel):
    """High-level KPI snapshot for the MSME business."""

    total_leads: int
    leads_by_stage: dict[str, int]
    lead_conversion_rate_pct: Decimal
    total_active_products: int
    low_stock_products: int
    total_orders: int
    pending_approvals: int
    total_revenue: Decimal
    total_gst_collected: Decimal
    pending_receivables: Decimal


class SalesTrendPoint(BaseModel):
    """Daily aggregated sales metrics."""

    date: date
    order_count: int
    revenue: Decimal
    gst_collected: Decimal


class SalesTrendResponse(BaseModel):
    """Time-series sales trend response."""

    days: int
    points: list[SalesTrendPoint]


class TopProductItem(BaseModel):
    """Top-selling product revenue and unit metrics."""

    product_id: uuid.UUID
    name: str
    sku: str
    units_sold: int
    total_revenue: Decimal
    current_stock_qty: int


class TopProductsResponse(BaseModel):
    """Top products leaderboard response."""

    limit: int
    products: list[TopProductItem]


class PaymentStatusSlice(BaseModel):
    """Aggregated count and amount for a payment status or method."""

    key: str
    count: int
    total_amount: Decimal


class PaymentStatusBreakdownResponse(BaseModel):
    """Breakdown of payments by status and payment method."""

    by_status: list[PaymentStatusSlice]
    by_method: list[PaymentStatusSlice]

