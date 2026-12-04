"""Pydantic schemas for WhatsApp OTP authentication and JWT tokens."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from app.core.security import normalize_whatsapp_number
from app.schemas.user import UserResponse


class _PhoneMixin(BaseModel):
    """Validates and normalizes a WhatsApp phone number."""

    phone_number: str = Field(
        ...,
        min_length=10,
        max_length=20,
        examples=["+919820012345"],
    )

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return normalize_whatsapp_number(value)


class SendOTPRequest(_PhoneMixin):
    """Request payload to dispatch a WhatsApp OTP."""


class SendOTPResponse(BaseModel):
    """Response returned after issuing a mock WhatsApp OTP."""

    message: str
    whatsapp_id: str
    expires_in: int
    mock_otp: str | None = Field(
        default=None,
        description="Returned only in non-production environments for testing.",
    )


class VerifyOTPRequest(_PhoneMixin):
    """Request payload to verify OTP and receive a JWT."""

    otp: str = Field(..., min_length=4, max_length=8, examples=["123456"])
    business_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional business name when registering a new WhatsApp account.",
    )
    locale: str | None = Field(
        default=None,
        min_length=2,
        max_length=16,
        description="Preferred language code (defaults to 'hi').",
    )


class TokenResponse(BaseModel):
    """JWT access token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    is_new_user: bool
    user: UserResponse


class TokenPayload(BaseModel):
    """Decoded JWT claims."""

    sub: str
    whatsapp_id: str
    type: str
    iat: int
    exp: int

