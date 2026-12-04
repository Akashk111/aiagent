"""Shared FastAPI query parameter dependencies."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Query


@dataclass(frozen=True)
class PaginationParams:
    """Resolved offset/limit pagination parameters."""

    skip: int
    limit: int


def get_pagination_params(
    skip: int = Query(default=0, ge=0, description="Number of records to skip."),
    limit: int = Query(default=20, ge=1, le=500, description="Maximum records to return (max 500)."),
    page: int | None = Query(default=None, ge=1, description="Optional 1-based page number (overrides skip when set)."),
    page_size: int | None = Query(default=None, ge=1, le=500, description="Optional page size (overrides limit when set)."),
) -> PaginationParams:
    """Resolve skip/limit parameters, preserving optional page/page_size compatibility."""
    effective_limit = page_size if page_size is not None else limit
    effective_skip = ((page - 1) * effective_limit) if page is not None else skip
    return PaginationParams(skip=effective_skip, limit=effective_limit)

