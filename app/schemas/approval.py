"""Pydantic schemas for the order approval workflow."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models import OrderStatus
from app.schemas.order import OrderResponse


class PendingApprovalItem(BaseModel):
    """Enriched pending order item shown in the owner approval queue."""

    order_id: uuid.UUID
    status: OrderStatus
    quantity: int
    unit_price: Decimal
    total_gst: Decimal
    grand_total: Decimal
    created_at: datetime
    lead_id: uuid.UUID
    customer_name: str
    whatsapp_number: str
    product_id: uuid.UUID
    product_name: str
    product_sku: str
    current_stock_qty: int
    stock_sufficient: bool


class ApprovalActionRequest(BaseModel):
    """Optional operator note or rejection reason."""

    reason: str | None = Field(default=None, max_length=500)


class ApprovalActionResponse(BaseModel):
    """Response returned after approving or rejecting a pending order."""

    message: str
    order: OrderResponse
    remaining_stock_qty: int

