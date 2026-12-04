"""Pydantic schemas for customer orders and approval workflow."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import OrderStatus


class OrderCreate(BaseModel):
    """Payload for creating a new order."""

    lead_id: uuid.UUID
    product_id: uuid.UUID
    quantity: int = Field(..., gt=0, examples=[5])
    unit_price: Decimal | None = Field(
        default=None,
        ge=0,
        decimal_places=2,
        description="Defaults to the product's sale_price when omitted.",
    )
    gst_rate: Decimal = Field(
        default=Decimal("5.00"),
        ge=0,
        le=28,
        description="GST percentage applied when total_gst is not explicitly provided.",
    )
    total_gst: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    status: OrderStatus = Field(
        default=OrderStatus.PENDING_APPROVAL,
        description="Initial status: 'draft' or 'pending_approval'.",
    )

    @field_validator("status")
    @classmethod
    def validate_initial_status(cls, value: OrderStatus) -> OrderStatus:
        if value not in {OrderStatus.DRAFT, OrderStatus.PENDING_APPROVAL}:
            raise ValueError("Initial order status must be 'draft' or 'pending_approval'.")
        return value


class OrderRejectRequest(BaseModel):
    """Optional rejection reason payload."""

    reason: str | None = Field(default=None, max_length=500)


class OrderStatusUpdate(BaseModel):
    """Payload for updating an order's lifecycle status."""

    status: OrderStatus


class OrderResponse(BaseModel):
    """Serialized order representation."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    lead_id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    unit_price: Decimal
    total_gst: Decimal
    grand_total: Decimal
    status: OrderStatus
    approved_by: uuid.UUID | None
    approved_at: datetime | None
    created_at: datetime
    customer_name: str | None = None
    product_name: str | None = None
    product_sku: str | None = None

