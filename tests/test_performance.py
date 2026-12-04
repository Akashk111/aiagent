"""Performance benchmark and optimization verification for 500 mock orders."""

from __future__ import annotations

import asyncio
import gzip
import json
import time
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import patch

from sqlalchemy import create_engine, event
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import create_access_token
from app.main import app
from app.models import Lead, LeadStage, Order, OrderStatus, Product, User


@compiles(PG_UUID, "sqlite")
def _compile_pg_uuid_sqlite(_element, _compiler, **_kw) -> str:
    return "CHAR(36)"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_element, _compiler, **_kw) -> str:
    return "TEXT"


async def _asgi_get(
    path: str,
    *,
    query_string: str,
    headers: list[tuple[bytes, bytes]],
) -> tuple[int, dict[str, str], bytes]:
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query_string.encode("ascii"),
        "headers": headers,
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8000),
    }

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    status_code = 500
    resp_headers: dict[str, str] = {}
    chunks: list[bytes] = []

    async def send(message):
        nonlocal status_code, resp_headers
        if message["type"] == "http.response.start":
            status_code = message["status"]
            resp_headers = {
                k.decode("latin1").lower(): v.decode("latin1")
                for k, v in message.get("headers", [])
            }
        elif message["type"] == "http.response.body":
            chunks.append(message.get("body", b""))

    await app(scope, receive, send)
    return status_code, resp_headers, b"".join(chunks)


def run_benchmark() -> None:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)

    with TestSession() as db:
        owner = User(
            id=uuid.uuid4(),
            whatsapp_id="919820012345",
            business_name="Shree Ganesh Traders",
            locale="hi",
        )
        db.add(owner)
        db.flush()

        products = [
            Product(
                id=uuid.uuid4(),
                user_id=owner.id,
                name=f"Textile Item {i}",
                sku=f"SKU-{i:03d}",
                hsn_code="5208",
                cost_price=Decimal("400.00"),
                sale_price=Decimal("650.00"),
                stock_qty=1000,
                reorder_level=20,
                is_active=True,
            )
            for i in range(5)
        ]
        leads = [
            Lead(
                id=uuid.uuid4(),
                user_id=owner.id,
                whatsapp_number=f"9198111000{i:02d}",
                customer_name=f"Customer {i}",
                product_interest="Textiles",
                stage=LeadStage.ORDERED,
            )
            for i in range(10)
        ]
        db.add_all(products + leads)
        db.flush()

        now = datetime.now(timezone.utc)
        orders = [
            Order(
                id=uuid.uuid4(),
                lead_id=leads[i % len(leads)].id,
                product_id=products[i % len(products)].id,
                quantity=(i % 10) + 1,
                unit_price=Decimal("650.00"),
                total_gst=Decimal("32.50"),
                grand_total=Decimal("682.50"),
                status=OrderStatus.CONFIRMED if i % 2 == 0 else OrderStatus.PAID,
                created_at=now - timedelta(minutes=i),
            )
            for i in range(500)
        ]
        db.add_all(orders)
        db.commit()
        owner_id = owner.id
        owner_wa = owner.whatsapp_id

    def override_get_db():
        s = TestSession()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = override_get_db
    token, _ = create_access_token(owner_id, owner_wa)

    # Patch user lookup engine/SessionLocal in get_current_user cleanly via override_get_db
    # (get_current_user already uses Depends(get_db)).
    query_count = 0

    def count_queries(*_args):
        nonlocal query_count
        query_count += 1

    event.listen(engine, "before_cursor_execute", count_queries)

    headers = [
        (b"authorization", f"Bearer {token}".encode("ascii")),
        (b"accept-encoding", b"gzip"),
    ]

    # Warm-up call (JWT / route setup)
    asyncio.run(_asgi_get("/api/orders", query_string="skip=0&limit=20", headers=headers))

    # Benchmark 500 orders list API
    query_count = 0
    t0 = time.perf_counter()
    status_code, resp_headers, raw_body = asyncio.run(
        _asgi_get("/api/orders", query_string="skip=0&limit=500", headers=headers)
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000

    assert status_code == 200, f"Expected 200, got {status_code}: {raw_body!r}"
    assert resp_headers.get("content-encoding") == "gzip", resp_headers
    payload = json.loads(gzip.decompress(raw_body).decode("utf-8"))
    assert payload["total"] == 500
    assert len(payload["items"]) == 500
    assert payload["skip"] == 0
    assert payload["limit"] == 500
    assert payload["items"][0]["customer_name"] is not None
    assert payload["items"][0]["product_name"] is not None
    # User auth lookup (1) + COUNT(*) (1) + eager-loaded orders/leads/products (1) + selectinload payments (1) = 4 queries (NO N+1!)
    orders_query_count = query_count
    assert orders_query_count <= 5, f"Too many SQL queries (possible N+1): {orders_query_count}"
    assert elapsed_ms < 500.0, f"List API exceeded 500ms budget: {elapsed_ms:.2f}ms"

    # Verify analytics caching (60s TTL) with mocked Redis
    fake_store: dict[str, tuple[str, int]] = {}
    with (
        patch("app.core.cache.cache.get_json", side_effect=lambda k: json.loads(fake_store[k][0]) if k in fake_store else None),
        patch("app.core.cache.cache.set_json", side_effect=lambda k, v, ttl=60: fake_store.__setitem__(k, (json.dumps(v), ttl)) or True),
    ):
        s1, _, b1 = asyncio.run(_asgi_get("/api/analytics/summary", query_string="", headers=headers))
        assert s1 == 200
        assert f"analytics:summary:{owner_id}" in fake_store
        assert fake_store[f"analytics:summary:{owner_id}"][1] == 60
        query_count = 0
        s2, _, _ = asyncio.run(_asgi_get("/api/analytics/summary", query_string="", headers=headers))
        assert s2 == 200
        assert query_count <= 1  # Only auth user lookup; analytics served from cache

    app.dependency_overrides.clear()
    print(
        f"500-order list benchmark PASSED: {elapsed_ms:.2f}ms, "
        f"queries={orders_query_count}, gzip=enabled, analytics_cache_ttl=60s"
    )


if __name__ == "__main__":
    run_benchmark()
