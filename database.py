"""Compatibility re-export for root-level database imports."""

from app.core.database import DATABASE_URL, Base, SessionLocal, engine, get_db

__all__ = ["DATABASE_URL", "Base", "SessionLocal", "engine", "get_db"]
