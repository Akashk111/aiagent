"""Application settings loaded from environment variables."""

from __future__ import annotations

import json
import os
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()


def _parse_origins(raw: str) -> list[str]:
    cleaned = raw.strip()
    if cleaned.startswith("["):
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass
    return [item.strip() for item in cleaned.split(",") if item.strip()]


class Settings(BaseModel):
    """Runtime configuration for the FastAPI application."""

    app_name: str = Field(default="MSME AI Operations Copilot")
    app_version: str = Field(default="0.1.0")
    app_env: str = Field(default_factory=lambda: os.getenv("APP_ENV", "development"))

    database_url: str = Field(
        default_factory=lambda: os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://postgres:postgres@localhost:5432/msme_copilot",
        )
    )
    sql_echo: bool = Field(
        default_factory=lambda: os.getenv("SQL_ECHO", "false").lower() == "true"
    )

    jwt_secret_key: str = Field(
        default_factory=lambda: (
            os.getenv("SECRET_KEY")
            or os.getenv(
                "JWT_SECRET_KEY",
                "dev-only-change-this-secret-key-in-production-32bytes",
            )
        )
    )
    jwt_algorithm: str = Field(
        default_factory=lambda: (
            os.getenv("ALGORITHM") or os.getenv("JWT_ALGORITHM", "HS256")
        )
    )
    access_token_expire_minutes: int = Field(
        default_factory=lambda: int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    )

    otp_expire_seconds: int = Field(
        default_factory=lambda: int(os.getenv("OTP_EXPIRE_SECONDS", "300"))
    )
    mock_otp_code: str | None = Field(
        default_factory=lambda: os.getenv("MOCK_OTP_CODE") or None
    )

    anthropic_api_key: str | None = Field(
        default_factory=lambda: os.getenv("ANTHROPIC_API_KEY") or None
    )
    openai_api_key: str | None = Field(
        default_factory=lambda: os.getenv("OPENAI_API_KEY") or None
    )
    bhashini_api_key: str | None = Field(
        default_factory=lambda: os.getenv("BHASHINI_API_KEY") or None
    )

    whatsapp_api_token: str | None = Field(
        default_factory=lambda: os.getenv("WHATSAPP_API_TOKEN") or None
    )
    whatsapp_verify_token: str = Field(
        default_factory=lambda: os.getenv(
            "WHATSAPP_VERIFY_TOKEN", "msme_copilot_verify_token"
        )
    )
    whatsapp_app_secret: str | None = Field(
        default_factory=lambda: os.getenv("WHATSAPP_APP_SECRET") or None
    )
    whatsapp_webhook_rate_limit: int = Field(
        default_factory=lambda: int(
            os.getenv("WHATSAPP_WEBHOOK_RATE_LIMIT", "100")
        )
    )

    razorpay_key_id: str | None = Field(
        default_factory=lambda: os.getenv("RAZORPAY_KEY_ID") or None
    )
    razorpay_key_secret: str | None = Field(
        default_factory=lambda: os.getenv("RAZORPAY_KEY_SECRET") or None
    )
    razorpay_webhook_secret: str = Field(
        default_factory=lambda: os.getenv(
            "RAZORPAY_WEBHOOK_SECRET", "dev_razorpay_webhook_secret"
        )
    )

    redis_url: str | None = Field(
        default_factory=lambda: os.getenv("REDIS_URL", "redis://localhost:6379/0") or None
    )
    analytics_cache_ttl: int = Field(
        default_factory=lambda: int(os.getenv("ANALYTICS_CACHE_TTL", "60"))
    )

    cors_origins: list[str] = Field(
        default_factory=lambda: _parse_origins(
            os.getenv("CORS_ORIGINS")
            or os.getenv("ALLOWED_ORIGINS")
            or "http://localhost:3000,http://localhost:5173"
        )
    )


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


settings = get_settings()
