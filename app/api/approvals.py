"""Order approval workflow API endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Body, Depends
from sqlalchemy.orm import Session

from app.api.deps import PaginationParams, get_pagination_params
from app.core.database import get_db
from app.core.security import get_current_user, require_auth
from app.crud.order import approve_order, list_pending_approvals, reject_order
from app.crud.product import get_product
from app.models import User
from app.schemas.approval import (
    ApprovalActionRequest,
    ApprovalActionResponse,
    PendingApprovalItem,
)
from app.schemas.common import PaginatedResponse
from app.schemas.order import OrderResponse

router = APIRouter(prefix="/approvals", tags=["Approvals"])


@router.get(
    "/pending",
    response_model=PaginatedResponse[PendingApprovalItem],
    summary="List pending order approvals",
    description="Return a paginated queue of orders awaiting owner approval, enriched with customer and stock sufficiency details.",
)
@require_auth
def get_pending_approvals(
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[PendingApprovalItem]:
    rows, total = list_pending_approvals(
        db,
        user_id=current_user.id,
        skip=pagination.skip,
        limit=pagination.limit,
    )
    items = [
        PendingApprovalItem(
            order_id=order.id,
            status=order.status,
            quantity=order.quantity,
            unit_price=order.unit_price,
            total_gst=order.total_gst,
            grand_total=order.grand_total,
            created_at=order.created_at,
            lead_id=lead.id,
            customer_name=lead.customer_name,
            whatsapp_number=lead.whatsapp_number,
            product_id=product.id,
            product_name=product.name,
            product_sku=product.sku,
            current_stock_qty=product.stock_qty,
            stock_sufficient=product.stock_qty >= order.quantity,
        )
        for order, lead, product in rows
    ]
    return PaginatedResponse.create(
        items=items,
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.post(
    "/{order_id}/approve",
    response_model=ApprovalActionResponse,
    summary="Approve a pending order",
    description="Approve a pending order, atomically deduct product stock, mark the order 'confirmed', and advance the lead to 'ordered'.",
    responses={
        404: {"description": "Order not found."},
        409: {"description": "Order cannot be approved or product stock is insufficient."},
    },
)
@require_auth
def post_approve_order(
    order_id: uuid.UUID,
    _payload: ApprovalActionRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApprovalActionResponse:
    order = approve_order(db, user_id=current_user.id, order_id=order_id)
    product = get_product(db, user_id=current_user.id, product_id=order.product_id)
    return ApprovalActionResponse(
        message="Order approved and inventory deducted.",
        order=OrderResponse.model_validate(order),
        remaining_stock_qty=product.stock_qty,
    )


@router.post(
    "/{order_id}/reject",
    response_model=ApprovalActionResponse,
    summary="Reject a pending order",
    description="Reject an order (and restore stock if previously confirmed), recording an optional reason in audit_logs.",
    responses={
        404: {"description": "Order not found."},
        409: {"description": "Order cannot be rejected in its current status."},
    },
)
@require_auth
def post_reject_order(
    order_id: uuid.UUID,
    payload: ApprovalActionRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApprovalActionResponse:
    order = reject_order(
        db,
        user_id=current_user.id,
        order_id=order_id,
        reason=payload.reason if payload else None,
    )
    product = get_product(db, user_id=current_user.id, product_id=order.product_id)
    return ApprovalActionResponse(
        message="Order rejected.",
        order=OrderResponse.model_validate(order),
        remaining_stock_qty=product.stock_qty,
    )

