"""Common API response, pagination, and error schemas."""

from __future__ import annotations

import math
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class HealthResponse(BaseModel):
    """Health check payload."""

    status: str
    database: str
    timestamp: datetime
    service: str
    version: str


class MessageResponse(BaseModel):
    """Generic message response."""

    message: str


class ErrorResponse(BaseModel):
    """Consistent error envelope returned across all API error responses."""

    error: str = Field(..., examples=["Resource not found"])
    code: int = Field(..., examples=[404])


class FieldErrorDetail(BaseModel):
    """Field-level validation error detail for 422 responses."""

    field: str = Field(..., examples=["body.phone_number"])
    message: str = Field(..., examples=["Field required"])
    type: str = Field(..., examples=["missing"])


class ValidationErrorResponse(ErrorResponse):
    """Consistent 422 validation error response with field-level details."""

    details: list[FieldErrorDetail] = Field(default_factory=list)


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated list envelope supporting skip/limit and page metadata."""

    items: list[T]
    total: int = Field(..., ge=0)
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1)
    page: int = Field(..., ge=1)
    page_size: int = Field(..., ge=1)
    total_pages: int = Field(..., ge=0)

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        skip: int = 0,
        limit: int = 20,
    ) -> PaginatedResponse[T]:
        """Build a paginated response from skip and limit."""
        page = (skip // limit) + 1
        total_pages = math.ceil(total / limit) if total > 0 else 0
        return cls(
            items=items,
            total=total,
            skip=skip,
            limit=limit,
            page=page,
            page_size=limit,
            total_pages=total_pages,
        )
