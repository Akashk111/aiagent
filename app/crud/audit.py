"""Audit logging helpers and query operations."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, lazyload

from app.models import AuditAction, AuditLog

RECORD_TYPE_MAP: dict[str, str] = {
    "user": "users",
    "users": "users",
    "lead": "leads",
    "leads": "leads",
    "product": "products",
    "products": "products",
    "order": "orders",
    "orders": "orders",
    "payment": "payments",
    "payments": "payments",
    "audit_log": "audit_logs",
    "audit_logs": "audit_logs",
}


def to_jsonable(value: Any) -> Any:
    """Convert ORM field values into JSONB-serializable primitives."""
    if isinstance(value, enum.Enum):
        return value.value
    if isinstance(value, (uuid.UUID, Decimal)):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: to_jsonable(v) for k, v in value.items()}
    if isinstance(value, list):
        return [to_jsonable(v) for v in value]
    return value


def snapshot_fields(obj: Any, fields: tuple[str, ...]) -> dict[str, Any]:
    """Extract a JSONB-ready dictionary of selected model attributes."""
    return {field: to_jsonable(getattr(obj, field)) for field in fields}


def record_audit_log(
    db: Session,
    *,
    table_name: str,
    record_id: uuid.UUID,
    action: AuditAction,
    changed_by: uuid.UUID,
    old_value: dict[str, Any] | None = None,
    new_value: dict[str, Any] | None = None,
) -> AuditLog:
    """Add an immutable AuditLog entry to the active database session."""
    entry = AuditLog(
        table_name=table_name,
        record_id=record_id,
        action=action,
        old_value=to_jsonable(old_value) if old_value is not None else None,
        new_value=to_jsonable(new_value) if new_value is not None else None,
        changed_by=changed_by,
    )
    db.add(entry)
    return entry


def paginate_query(
    db: Session,
    stmt: Select[Any],
    *,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Any], int]:
    """Execute a paginated SQLAlchemy select and return (items, total_count)."""
    count_stmt = select(func.count()).select_from(
        stmt.options(lazyload("*")).order_by(None).subquery()
    )
    total = int(db.scalar(count_stmt) or 0)
    items = list(db.scalars(stmt.offset(skip).limit(limit)).all())
    return items, total


def normalize_record_type(record_type: str) -> str:
    """Normalize singular or plural entity names to database table names."""
    normalized = RECORD_TYPE_MAP.get(record_type.strip().lower())
    if normalized is None:
        supported = ", ".join(sorted(set(RECORD_TYPE_MAP.values())))
        raise ValueError(f"Unsupported record_type '{record_type}'. Expected one of: {supported}.")
    return normalized


def list_audit_logs(
    db: Session,
    *,
    user_id: uuid.UUID,
    table_name: str | None = None,
    action: AuditAction | None = None,
    from_date: datetime | None = None,
    to_date: datetime | None = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[AuditLog], int]:
    """List audit logs initiated by the given user with optional filters."""
    stmt = select(AuditLog).where(AuditLog.changed_by == user_id)
    if table_name:
        stmt = stmt.where(AuditLog.table_name == normalize_record_type(table_name))
    if action is not None:
        stmt = stmt.where(AuditLog.action == action)
    if from_date is not None:
        stmt = stmt.where(AuditLog.changed_at >= from_date)
    if to_date is not None:
        stmt = stmt.where(AuditLog.changed_at <= to_date)

    stmt = stmt.order_by(AuditLog.changed_at.desc())
    return paginate_query(db, stmt, skip=skip, limit=limit)


def get_record_audit_logs(
    db: Session,
    *,
    user_id: uuid.UUID,
    record_type: str,
    record_id: uuid.UUID,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[AuditLog], int]:
    """List audit history for a specific record owned/changed by the user."""
    table_name = normalize_record_type(record_type)
    stmt = (
        select(AuditLog)
        .where(
            AuditLog.changed_by == user_id,
            AuditLog.table_name == table_name,
            AuditLog.record_id == record_id,
        )
        .order_by(AuditLog.changed_at.desc())
    )
    return paginate_query(db, stmt, skip=skip, limit=limit)

