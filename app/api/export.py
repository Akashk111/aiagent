"""CSV export API endpoints for inventory and orders."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_auth
from app.models import OrderStatus, User
from app.services.export import export_inventory_csv, export_orders_csv

router = APIRouter(prefix="/export", tags=["Exports"])


@router.get(
    "/inventory",
    summary="Export inventory as CSV",
    description="Download the business product catalog and stock levels as a CSV file.",
    responses={200: {"content": {"text/csv": {}}, "description": "CSV file download."}},
)
@require_auth
def export_inventory(
    low_stock: bool | None = Query(default=None, description="Filter to low-stock items when true."),
    is_active: bool | None = Query(default=None, description="Filter by active status."),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    csv_data = export_inventory_csv(
        db,
        user_id=current_user.id,
        low_stock=low_stock,
        is_active=is_active,
    )
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="inventory_export.csv"'
        },
    )


@router.get(
    "/orders",
    summary="Export orders as CSV",
    description="Download customer orders joined with customer and product details as a CSV file.",
    responses={200: {"content": {"text/csv": {}}, "description": "CSV file download."}},
)
@require_auth
def export_orders(
    order_status: OrderStatus | None = Query(default=None, alias="status", description="Filter by order status."),
    from_date: datetime | None = Query(default=None, description="Include orders created at or after this timestamp."),
    to_date: datetime | None = Query(default=None, description="Include orders created at or before this timestamp."),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    csv_data = export_orders_csv(
        db,
        user_id=current_user.id,
        status=order_status,
        from_date=from_date,
        to_date=to_date,
    )
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="orders_export.csv"'
        },
    )

