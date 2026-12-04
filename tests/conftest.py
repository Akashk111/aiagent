"""Shared pytest fixtures and SQLite compatibility adapters for PostgreSQL types."""

from __future__ import annotations

import uuid
from collections.abc import Generator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password, otp_store, token_blocklist
from app.main import app
from app.models import Lead, LeadStage, Product, User


@compiles(PG_UUID, "sqlite")
def _compile_pg_uuid_sqlite(_element, _compiler, **_kw) -> str:
    return "CHAR(36)"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_element, _compiler, **_kw) -> str:
    return "TEXT"


@pytest.fixture
def db_engine():
    """Create a fresh in-memory SQLite engine per test with FK enforcement."""
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _enable_sqlite_fks(dbapi_conn, _connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def db_session(db_engine) -> Generator[Session, None, None]:
    """Provide a clean SQLAlchemy Session bound to the test database."""
    TestingSessionLocal = sessionmaker(
        bind=db_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        class_=Session,
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_engine) -> Generator[TestClient, None, None]:
    """FastAPI TestClient with get_db overridden to use the isolated test DB."""
    TestingSessionLocal = sessionmaker(
        bind=db_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        class_=Session,
    )

    def _override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    with otp_store._lock:
        otp_store._records.clear()
    token_blocklist.clear()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session: Session) -> User:
    """Create a seeded MSME business owner in the test DB."""
    user = User(
        id=uuid.uuid4(),
        whatsapp_id="919820012345",
        business_name="Shree Ganesh Traders, Surat",
        locale="hi",
        password_hash=hash_password("AetherOps@123"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(test_user: User) -> dict[str, str]:
    """Bearer Authorization headers for test_user."""
    token, _ = create_access_token(
        user_id=test_user.id,
        whatsapp_id=test_user.whatsapp_id,
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_product(db_session: Session, test_user: User) -> Product:
    """Create a sample active product for test_user."""
    product = Product(
        user_id=test_user.id,
        name="Pure Cotton Saree",
        sku="SGT-SAR-001",
        hsn_code="5208",
        cost_price=Decimal("650.00"),
        sale_price=Decimal("950.00"),
        stock_qty=50,
        reorder_level=10,
        is_active=True,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


@pytest.fixture
def sample_lead(db_session: Session, test_user: User) -> Lead:
    """Create a sample customer lead for test_user."""
    lead = Lead(
        user_id=test_user.id,
        whatsapp_number="919811122334",
        customer_name="Meena Boutique, Jaipur",
        product_interest="Pure Cotton Saree",
        stage=LeadStage.QUOTED,
    )
    db_session.add(lead)
    db_session.commit()
    db_session.refresh(lead)
    return lead

