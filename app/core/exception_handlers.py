"""Global FastAPI exception handlers returning consistent JSON errors."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.crud.exceptions import (
    BusinessRuleError,
    ConflictError,
    EntityNotFoundError,
)

logger = logging.getLogger(__name__)


def error_payload(
    message: str,
    code: int,
    details: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build the standardized JSON error body."""
    body: dict[str, Any] = {"error": message, "code": code}
    if details is not None:
        body["details"] = details
    return body


def _format_validation_errors(errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    formatted: list[dict[str, Any]] = []
    for err in errors:
        loc_parts = [str(part) for part in err.get("loc", ())]
        formatted.append(
            {
                "field": ".".join(loc_parts) if loc_parts else "body",
                "message": str(err.get("msg", "Invalid value")),
                "type": str(err.get("type", "value_error")),
            }
        )
    return formatted


async def http_exception_handler(
    _request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    """Handle HTTP exceptions (including 404 Not Found) in standard format."""
    message = exc.detail if isinstance(exc.detail, str) else "Request failed"
    return JSONResponse(
        status_code=exc.status_code,
        content=error_payload(message, exc.status_code),
        headers=getattr(exc, "headers", None),
    )


async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError | ValidationError,
) -> JSONResponse:
    """Handle 422 request and schema validation errors with field-level details."""
    raw_errors = exc.errors()
    details = _format_validation_errors(raw_errors)  # type: ignore[arg-type]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_payload(
            "Request validation failed",
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
        ),
    )


async def entity_not_found_handler(
    _request: Request,
    exc: EntityNotFoundError,
) -> JSONResponse:
    """Handle domain 404 EntityNotFoundError."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_payload(exc.detail, status.HTTP_404_NOT_FOUND),
    )


async def conflict_error_handler(
    _request: Request,
    exc: ConflictError,
) -> JSONResponse:
    """Handle domain 409 ConflictError."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=error_payload(exc.detail, status.HTTP_409_CONFLICT),
    )


async def business_rule_error_handler(
    _request: Request,
    exc: BusinessRuleError,
) -> JSONResponse:
    """Handle domain 400 BusinessRuleError."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_payload(exc.detail, status.HTTP_400_BAD_REQUEST),
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Catch-all 500 Internal Server Error handler."""
    logger.exception(
        "Unhandled server error on %s %s: %s",
        request.method,
        request.url.path,
        exc,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_payload(
            "Internal server error",
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        ),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all global exception handlers on the FastAPI application."""
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(ValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(EntityNotFoundError, entity_not_found_handler)  # type: ignore[arg-type]
    app.add_exception_handler(ConflictError, conflict_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(BusinessRuleError, business_rule_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)

