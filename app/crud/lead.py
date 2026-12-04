"""CRUD operations for WhatsApp customer leads."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.crud.audit import paginate_query, record_audit_log, snapshot_fields
from app.crud.exceptions import ConflictError, EntityNotFoundError
from app.models import AuditAction, Lead, LeadStage
from app.schemas.lead import LeadCreate, LeadUpdate

_LEAD_AUDIT_FIELDS = (
    "whatsapp_number",
    "customer_name",
    "product_interest",
    "stage",
    "last_contact_at",
)


def list_leads(
    db: Session,
    *,
    user_id: uuid.UUID,
    stage: LeadStage | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Lead], int]:
    """List leads owned by user_id with optional stage and keyword filters."""
    stmt = select(Lead).where(Lead.user_id == user_id)
    if stage is not None:
        stmt = stmt.where(Lead.stage == stage)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Lead.customer_name.ilike(pattern),
                Lead.whatsapp_number.ilike(pattern),
                Lead.product_interest.ilike(pattern),
            )
        )
    stmt = stmt.order_by(Lead.last_contact_at.desc(), Lead.created_at.desc())
    return paginate_query(db, stmt, skip=skip, limit=limit)


def get_lead(db: Session, *, user_id: uuid.UUID, lead_id: uuid.UUID) -> Lead:
    """Fetch a lead owned by user_id or raise EntityNotFoundError."""
    lead = db.scalar(
        select(Lead).where(Lead.id == lead_id, Lead.user_id == user_id)
    )
    if lead is None:
        raise EntityNotFoundError("Lead not found.")
    return lead


def create_lead(db: Session, *, user_id: uuid.UUID, lead_in: LeadCreate) -> Lead:
    """Create a new lead for user_id and record an audit log entry."""
    lead = Lead(
        user_id=user_id,
        whatsapp_number=lead_in.whatsapp_number,
        customer_name=lead_in.customer_name,
        product_interest=lead_in.product_interest,
        stage=lead_in.stage,
        last_contact_at=lead_in.last_contact_at or datetime.now(timezone.utc),
    )
    db.add(lead)
    db.flush()

    record_audit_log(
        db,
        table_name="leads",
        record_id=lead.id,
        action=AuditAction.CREATE,
        changed_by=user_id,
        new_value=snapshot_fields(lead, _LEAD_AUDIT_FIELDS),
    )
    db.commit()
    db.refresh(lead)
    return lead


def update_lead(
    db: Session,
    *,
    user_id: uuid.UUID,
    lead_id: uuid.UUID,
    lead_in: LeadUpdate,
) -> Lead:
    """Update an existing lead and record changed fields in audit_logs."""
    lead = get_lead(db, user_id=user_id, lead_id=lead_id)
    updates = lead_in.model_dump(exclude_unset=True, exclude_none=True)
    if not updates:
        return lead

    old_value: dict[str, object] = {}
    new_value: dict[str, object] = {}
    for field, value in updates.items():
        current = getattr(lead, field)
        if current != value:
            old_value[field] = current
            new_value[field] = value
            setattr(lead, field, value)

    if new_value:
        record_audit_log(
            db,
            table_name="leads",
            record_id=lead.id,
            action=AuditAction.UPDATE,
            changed_by=user_id,
            old_value=old_value,
            new_value=new_value,
        )
        db.commit()
        db.refresh(lead)

    return lead


def delete_lead(db: Session, *, user_id: uuid.UUID, lead_id: uuid.UUID) -> None:
    """Delete a lead unless it is referenced by existing orders."""
    lead = get_lead(db, user_id=user_id, lead_id=lead_id)
    old_snapshot = snapshot_fields(lead, _LEAD_AUDIT_FIELDS)

    record_audit_log(
        db,
        table_name="leads",
        record_id=lead.id,
        action=AuditAction.DELETE,
        changed_by=user_id,
        old_value=old_snapshot,
    )
    db.delete(lead)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            "Cannot delete lead because it has associated orders."
        ) from exc

