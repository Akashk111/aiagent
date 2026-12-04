"""Pydantic schemas for WhatsApp customer leads."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.security import normalize_whatsapp_number
from app.models import LeadStage


class LeadCreate(BaseModel):
    """Payload for creating a customer lead."""

    whatsapp_number: str = Field(..., min_length=10, max_length=20, examples=["+919811122334"])
    customer_name: str = Field(..., min_length=1, max_length=255, examples=["Meena Boutique"])
    product_interest: str = Field(default="", max_length=500, examples=["Pure Cotton Saree"])
    stage: LeadStage = Field(default=LeadStage.NEW)
    last_contact_at: datetime | None = None

    @field_validator("whatsapp_number")
    @classmethod
    def validate_whatsapp_number(cls, value: str) -> str:
        return normalize_whatsapp_number(value)

    @field_validator("customer_name")
    @classmethod
    def validate_customer_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("customer_name cannot be blank.")
        return cleaned

    @field_validator("product_interest")
    @classmethod
    def strip_product_interest(cls, value: str) -> str:
        return value.strip()


class LeadUpdate(BaseModel):
    """Payload for updating an existing lead."""

    whatsapp_number: str | None = Field(default=None, min_length=10, max_length=20)
    customer_name: str | None = Field(default=None, min_length=1, max_length=255)
    product_interest: str | None = Field(default=None, max_length=500)
    stage: LeadStage | None = None
    last_contact_at: datetime | None = None

    @field_validator("whatsapp_number")
    @classmethod
    def validate_whatsapp_number(cls, value: str | None) -> str | None:
        return normalize_whatsapp_number(value) if value is not None else None

    @field_validator("customer_name")
    @classmethod
    def validate_customer_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("customer_name cannot be blank.")
        return cleaned

    @field_validator("product_interest")
    @classmethod
    def strip_product_interest(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None


class LeadResponse(BaseModel):
    """Serialized lead representation."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    whatsapp_number: str
    customer_name: str
    product_interest: str
    stage: LeadStage
    last_contact_at: datetime
    created_at: datetime

