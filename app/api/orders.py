"""Orders and approval workflow API endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import PaginationParams, get_pagination_params
from app.core.database import get_db
from app.core.security import get_current_user, require_auth
from app.crud.order import (
    approve_order,
    create_order,
    get_order,
    list_orders,
    reject_order,
    update_order_status,
)
from app.models import OrderStatus, User
from app.schemas.common import PaginatedResponse
from app.schemas.order import (
    OrderCreate,
    OrderRejectRequest,
    OrderResponse,
    OrderStatusUpdate,
)

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get(
    "",
    response_model=PaginatedResponse[OrderResponse],
    summary="List orders",
    description="Return a paginated list of orders belonging to the authenticated business, with optional status, lead, and product filters.",
)
@require_auth
def list_my_orders(
    order_status: OrderStatus | None = Query(default=None, alias="status", description="Filter by order status."),
    lead_id: uuid.UUID | None = Query(default=None, description="Filter by lead ID."),
    product_id: uuid.UUID | None = Query(default=None, description="Filter by product ID."),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[OrderResponse]:
    items, total = list_orders(
        db,
        user_id=current_user.id,
        status=order_status,
        lead_id=lead_id,
        product_id=product_id,
        skip=pagination.skip,
        limit=pagination.limit,
    )
    return PaginatedResponse.create(
        items=[OrderResponse.model_validate(item) for item in items],
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Get order details",
    description="Retrieve a single order owned by the authenticated business.",
    responses={404: {"description": "Order not found."}},
)
@require_auth
def get_my_order(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    order = get_order(db, user_id=current_user.id, order_id=order_id)
    return OrderResponse.model_validate(order)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an order",
    description="Create a draft or pending-approval order for a lead and active product, automatically calculating GST and grand total.",
    responses={
        400: {"description": "Product is inactive or invalid input."},
        404: {"description": "Lead or product not found."},
        409: {"description": "Insufficient product stock."},
    },
)
@require_auth
def create_my_order(
    payload: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    order = create_order(db, user_id=current_user.id, order_in=payload)
    return OrderResponse.model_validate(order)


@router.put(
    "/{order_id}/approve",
    response_model=OrderResponse,
    summary="Approve an order",
    description="Approve a draft or pending-approval order, atomically deducting product stock, setting status to 'confirmed', and advancing the lead stage.",
    responses={
        404: {"description": "Order not found."},
        409: {"description": "Order cannot be approved in its current state or stock is insufficient."},
    },
)
@require_auth
def approve_my_order(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    order = approve_order(db, user_id=current_user.id, order_id=order_id)
    return OrderResponse.model_validate(order)


@router.put(
    "/{order_id}/reject",
    response_model=OrderResponse,
    summary="Reject an order",
    description="Reject a draft, pending-approval, or confirmed order (restoring stock if it was confirmed).",
    responses={
        404: {"description": "Order not found."},
        409: {"description": "Paid, delivered, or already rejected orders cannot be rejected."},
    },
)
@require_auth
def reject_my_order(
    order_id: uuid.UUID,
    payload: OrderRejectRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    order = reject_order(
        db,
        user_id=current_user.id,
        order_id=order_id,
        reason=payload.reason if payload else None,
    )
    return OrderResponse.model_validate(order)


@router.put(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Update order status",
    description="Transition an order along allowed lifecycle states (e.g. draft -> pending_approval -> confirmed -> paid -> delivered).",
    responses={
        404: {"description": "Order not found."},
        409: {"description": "Invalid order status transition or insufficient stock."},
    },
)
@require_auth
def update_my_order_status(
    order_id: uuid.UUID,
    payload: OrderStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderResponse:
    order = update_order_status(
        db,
        user_id=current_user.id,
        order_id=order_id,
        new_status=payload.status,
    )
    return OrderResponse.model_validate(order)

