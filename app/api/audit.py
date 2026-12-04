"""Audit log query endpoints."""

from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import PaginationParams, get_pagination_params
from app.core.database import get_db
from app.core.security import get_current_user, require_auth
from app.crud.audit import get_record_audit_logs, list_audit_logs
from app.models import AuditAction, User
from app.schemas.audit import AuditLogResponse
from app.schemas.common import PaginatedResponse

router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get(
    "",
    response_model=PaginatedResponse[AuditLogResponse],
    summary="List audit logs",
    description="Return paginated audit trail entries for changes made by the authenticated user, with optional table, action, and timestamp filters.",
    responses={400: {"description": "Unsupported table_name filter."}},
)
@require_auth
def list_my_audit_logs(
    table_name: str | None = Query(default=None, description="Filter by record type/table (e.g. leads, products, orders)."),
    action: AuditAction | None = Query(default=None, description="Filter by mutation action (create, update, delete)."),
    from_date: datetime | None = Query(default=None, description="Include logs at or after this ISO-8601 timestamp."),
    to_date: datetime | None = Query(default=None, description="Include logs at or before this ISO-8601 timestamp."),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[AuditLogResponse]:
    try:
        items, total = list_audit_logs(
            db,
            user_id=current_user.id,
            table_name=table_name,
            action=action,
            from_date=from_date,
            to_date=to_date,
            skip=pagination.skip,
            limit=pagination.limit,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return PaginatedResponse.create(
        items=[AuditLogResponse.model_validate(item) for item in items],
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.get(
    "/{record_type}/{record_id}",
    response_model=PaginatedResponse[AuditLogResponse],
    summary="Get record audit history",
    description="Return paginated audit history for a specific record (e.g. `/api/audit/orders/{id}` or `/api/audit/products/{id}`).",
    responses={400: {"description": "Unsupported record_type."}},
)
@require_auth
def get_my_record_audit_logs(
    record_type: str,
    record_id: uuid.UUID,
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[AuditLogResponse]:
    try:
        items, total = get_record_audit_logs(
            db,
            user_id=current_user.id,
            record_type=record_type,
            record_id=record_id,
            skip=pagination.skip,
            limit=pagination.limit,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return PaginatedResponse.create(
        items=[AuditLogResponse.model_validate(item) for item in items],
        total=total,
        skip=pagination.skip,
        limit=pagination.limit,
    )

