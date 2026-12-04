"""Pydantic schemas for product catalog and inventory."""

from __future__ import annotations

import uuid
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


def _strip_required(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be blank.")
    return cleaned


class ProductCreate(BaseModel):
    """Payload for adding a product to the catalog."""

    name: str = Field(..., min_length=1, max_length=255, examples=["Pure Cotton Saree"])
    sku: str = Field(..., min_length=1, max_length=64, examples=["SGT-SAR-001"])
    hsn_code: str = Field(..., min_length=2, max_length=16, examples=["5208"])
    cost_price: Decimal = Field(..., ge=0, decimal_places=2)
    sale_price: Decimal = Field(..., ge=0, decimal_places=2)
    stock_qty: int = Field(default=0, ge=0)
    reorder_level: int = Field(default=10, ge=0)
    is_active: bool = Field(default=True)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return _strip_required(value, "name")

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, value: str) -> str:
        return _strip_required(value, "sku").upper()

    @field_validator("hsn_code")
    @classmethod
    def validate_hsn(cls, value: str) -> str:
        cleaned = _strip_required(value, "hsn_code")
        if not cleaned.isdigit():
            raise ValueError("hsn_code must contain digits only.")
        return cleaned


class ProductUpdate(BaseModel):
    """Payload for updating product details or stock levels."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    sku: str | None = Field(default=None, min_length=1, max_length=64)
    hsn_code: str | None = Field(default=None, min_length=2, max_length=16)
    cost_price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    stock_qty: int | None = Field(default=None, ge=0)
    reorder_level: int | None = Field(default=None, ge=0)
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        return _strip_required(value, "name") if value is not None else None

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, value: str | None) -> str | None:
        return _strip_required(value, "sku").upper() if value is not None else None

    @field_validator("hsn_code")
    @classmethod
    def validate_hsn(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = _strip_required(value, "hsn_code")
        if not cleaned.isdigit():
            raise ValueError("hsn_code must contain digits only.")
        return cleaned


class ProductResponse(BaseModel):
    """Serialized product representation."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    sku: str
    hsn_code: str
    cost_price: Decimal
    sale_price: Decimal
    stock_qty: int
    reorder_level: int
    is_active: bool

    @computed_field
    @property
    def is_low_stock(self) -> bool:
        """Flag whether stock is at or below reorder_level."""
        return self.stock_qty <= self.reorder_level

