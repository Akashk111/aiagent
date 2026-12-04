"""Domain exceptions raised by the CRUD layer and mapped to HTTP status codes."""

from __future__ import annotations


class CRUDError(Exception):
    """Base exception for CRUD failures."""

    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class EntityNotFoundError(CRUDError):
    """Raised when a requested entity does not exist or is not owned by the user."""


class ConflictError(CRUDError):
    """Raised on uniqueness conflicts, stock shortages, or invalid state transitions."""


class BusinessRuleError(CRUDError):
    """Raised when input violates a business rule."""

