"""API router aggregation."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.analytics import router as analytics_router
from app.api.approvals import router as approvals_router
from app.api.audit import router as audit_router
from app.api.auth import router as auth_router
from app.api.export import router as export_router
from app.api.health import router as health_router
from app.api.leads import router as leads_router
from app.api.orders import router as orders_router
from app.api.products import router as products_router
from app.api.users import router as users_router
from app.api.webhooks import router as webhooks_router

api_router = APIRouter(prefix="/api")
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(leads_router)
api_router.include_router(products_router)
api_router.include_router(orders_router)
api_router.include_router(approvals_router)
api_router.include_router(webhooks_router)
api_router.include_router(analytics_router)
api_router.include_router(export_router)
api_router.include_router(audit_router)

__all__ = ["api_router"]
