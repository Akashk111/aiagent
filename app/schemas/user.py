"""Pydantic schemas for MSME user management and registration."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.security import normalize_whatsapp_number


class UserBase(BaseModel):
    """Shared user attributes."""

    business_name: str = Field(..., min_length=1, max_length=255)
    locale: str = Field(default="hi", min_length=2, max_length=16)

    @field_validator("business_name")
    @classmethod
    def strip_business_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("business_name cannot be blank.")
        return cleaned

    @field_validator("locale")
    @classmethod
    def normalize_locale(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not cleaned:
            raise ValueError("locale cannot be blank.")
        return cleaned


class UserCreate(UserBase):
    """Internal payload for creating a user."""

    whatsapp_id: str = Field(..., min_length=10, max_length=32)
    password_hash: str | None = None


class UserRegister(UserBase):
    """Public registration payload for creating an owner account with password."""

    whatsapp_id: str = Field(..., min_length=10, max_length=20, examples=["+919820012345"])
    password: str = Field(..., min_length=6, max_length=72, examples=["AetherOps@123"])

    @field_validator("whatsapp_id")
    @classmethod
    def validate_whatsapp_id(cls, value: str) -> str:
        return normalize_whatsapp_number(value)


class UserUpdateRequest(BaseModel):
    """Payload for updating the authenticated user's profile."""

    business_name: str | None = Field(default=None, min_length=1, max_length=255)
    locale: str | None = Field(default=None, min_length=2, max_length=16)

    @field_validator("business_name")
    @classmethod
    def strip_business_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("business_name cannot be blank.")
        return cleaned

    @field_validator("locale")
    @classmethod
    def normalize_locale(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().lower()
        if not cleaned:
            raise ValueError("locale cannot be blank.")
        return cleaned


class UserResponse(BaseModel):
    """Public representation of a user profile (never exposes password_hash)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    whatsapp_id: str
    business_name: str
    locale: str
    created_at: datetime
