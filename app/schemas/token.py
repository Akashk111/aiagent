"""Pydantic schemas for JWT tokens, login, and logout."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from app.core.security import normalize_whatsapp_number
from app.schemas.user import UserResponse


class Token(BaseModel):
    """Standard JWT bearer token response."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    """Decoded JWT token payload claims."""

    sub: str
    whatsapp_id: str | None = None
    type: str = "access"
    jti: str | None = None
    iat: int | None = None
    exp: int | None = None


class LoginRequest(BaseModel):
    """Password-based login request payload."""

    whatsapp_id: str = Field(..., min_length=10, max_length=20, examples=["+919820012345"])
    password: str = Field(..., min_length=1, max_length=72, examples=["AetherOps@123"])

    @field_validator("whatsapp_id")
    @classmethod
    def validate_whatsapp_id(cls, value: str) -> str:
        return normalize_whatsapp_number(value)


class LoginResponse(Token):
    """Login response containing JWT access token and user profile."""

    user: UserResponse


class LogoutRequest(BaseModel):
    """Optional logout payload carrying the token to revoke server-side."""

    token: str | None = Field(default=None, min_length=1)


class LogoutResponse(BaseModel):
    """Logout confirmation response."""

    message: str = "Successfully logged out."
