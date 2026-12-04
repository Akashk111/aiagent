"""Health check endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Test PostgreSQL connectivity and return service health status with UTC timestamp.",
)
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Return service health and PostgreSQL connectivity status."""
    db_connected = True
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        db_connected = False

    return HealthResponse(
        status="healthy" if db_connected else "unhealthy",
        database="connected" if db_connected else "disconnected",
        timestamp=datetime.now(timezone.utc),
        service=settings.app_name,
        version=settings.app_version,
    )
