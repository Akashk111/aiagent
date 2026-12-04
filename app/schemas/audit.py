"""Pydantic schemas for audit log records."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models import AuditAction


class AuditLogResponse(BaseModel):
    """Serialized audit trail record."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    table_name: str
    record_id: uuid.UUID
    action: AuditAction
    old_value: dict[str, Any] | None
    new_value: dict[str, Any] | None
    changed_by: uuid.UUID
    changed_at: datetime

