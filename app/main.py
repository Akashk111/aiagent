"""FastAPI application entrypoint for the MSME AI Operations Copilot."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.api import api_router
from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.middleware import JWTAuthMiddleware, RateLimitMiddleware


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    application = FastAPI(
        title=settings.app_name,
        description="WhatsApp-native AI Operations Copilot backend for Indian MSMEs.",
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    register_exception_handlers(application)

    # Middleware execution order is outermost-last:
    # CORSMiddleware -> GZipMiddleware -> RateLimitMiddleware -> JWTAuthMiddleware -> router
    application.add_middleware(JWTAuthMiddleware)
    application.add_middleware(
        RateLimitMiddleware,
        path_prefix="/api/webhooks/whatsapp",
        max_requests=settings.whatsapp_webhook_rate_limit,
        window_seconds=60,
    )
    application.add_middleware(GZipMiddleware, minimum_size=500)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(api_router)
    return application


app = create_app()
