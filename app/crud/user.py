"""CRUD operations for MSME user accounts."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.crud.audit import record_audit_log
from app.crud.exceptions import ConflictError
from app.models import AuditAction, User
from app.schemas.user import UserCreate, UserRegister, UserUpdateRequest


def get_user_by_id(db: Session, user_id: uuid.UUID) -> User | None:
    """Fetch a user by primary UUID."""
    return db.get(User, user_id)


def get_user_by_whatsapp_id(db: Session, whatsapp_id: str) -> User | None:
    """Fetch a user by normalized WhatsApp ID."""
    stmt = select(User).where(User.whatsapp_id == whatsapp_id)
    return db.scalar(stmt)


def create_user(db: Session, user_in: UserCreate) -> User:
    """Create and persist a new user along with an audit log entry."""
    user = User(
        whatsapp_id=user_in.whatsapp_id,
        business_name=user_in.business_name,
        locale=user_in.locale,
        password_hash=user_in.password_hash,
    )
    db.add(user)
    db.flush()

    record_audit_log(
        db,
        table_name="users",
        record_id=user.id,
        action=AuditAction.CREATE,
        changed_by=user.id,
        new_value={
            "whatsapp_id": user.whatsapp_id,
            "business_name": user.business_name,
            "locale": user.locale,
        },
    )
    db.commit()
    db.refresh(user)
    return user


def register_user(db: Session, user_in: UserRegister) -> User:
    """Register a new MSME owner account with a bcrypt-hashed password."""
    existing = get_user_by_whatsapp_id(db, user_in.whatsapp_id)
    if existing is not None:
        raise ConflictError("An account with this WhatsApp ID already exists.")

    return create_user(
        db,
        UserCreate(
            whatsapp_id=user_in.whatsapp_id,
            business_name=user_in.business_name,
            locale=user_in.locale,
            password_hash=hash_password(user_in.password),
        ),
    )


def authenticate_user(
    db: Session,
    *,
    whatsapp_id: str,
    password: str,
) -> User | None:
    """Validate WhatsApp ID and bcrypt password; return User or None."""
    user = get_user_by_whatsapp_id(db, whatsapp_id)
    if user is None or not user.password_hash:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def get_or_create_user(
    db: Session,
    whatsapp_id: str,
    business_name: str | None = None,
    locale: str | None = None,
) -> tuple[User, bool]:
    """Return an existing user or create a new one; returns (user, is_new)."""
    existing = get_user_by_whatsapp_id(db, whatsapp_id)
    if existing is not None:
        return existing, False

    resolved_name = (business_name or "").strip() or f"MSME {whatsapp_id[-4:]}"
    resolved_locale = (locale or "hi").strip().lower() or "hi"

    user = create_user(
        db,
        UserCreate(
            whatsapp_id=whatsapp_id,
            business_name=resolved_name,
            locale=resolved_locale,
        ),
    )
    return user, True


def update_user(
    db: Session,
    user: User,
    user_in: UserUpdateRequest,
) -> User:
    """Update allowed profile fields on a user and record an audit log entry."""
    updates = user_in.model_dump(exclude_unset=True, exclude_none=True)
    if not updates:
        return user

    old_value: dict[str, str] = {}
    new_value: dict[str, str] = {}
    for field, value in updates.items():
        current = getattr(user, field)
        if current != value:
            old_value[field] = current
            new_value[field] = value
            setattr(user, field, value)

    if new_value:
        record_audit_log(
            db,
            table_name="users",
            record_id=user.id,
            action=AuditAction.UPDATE,
            changed_by=user.id,
            old_value=old_value,
            new_value=new_value,
        )
        db.commit()
        db.refresh(user)

    return user
