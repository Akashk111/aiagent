"""WhatsApp webhook, Razorpay webhook signature verification, and retry tests."""

from __future__ import annotations

import hashlib
import hmac
import json
from decimal import Decimal
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.retry import ExternalAPIError, retry_external_api
from app.models import (
    ConversationHistory,
    Lead,
    Order,
    OrderStatus,
    Payment,
    PaymentStatus,
    Product,
    User,
)


def test_whatsapp_webhook_verification_challenge(client: TestClient) -> None:
    ok_resp = client.get(
        "/api/webhooks/whatsapp",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": settings.whatsapp_verify_token,
            "hub.challenge": "challenge_12345",
        },
    )
    assert ok_resp.status_code == 200
    assert ok_resp.text == "challenge_12345"

    bad_resp = client.get(
        "/api/webhooks/whatsapp",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "wrong_token",
            "hub.challenge": "challenge_12345",
        },
    )
    assert bad_resp.status_code == 403


def test_whatsapp_webhook_returns_200_and_processes_order_intent(
    client: TestClient,
    db_session: Session,
    test_user: User,
    sample_product: Product,
) -> None:
    resp = client.post(
        "/api/webhooks/whatsapp",
        json={
            "from_number": "+919877766554",
            "to_number": test_user.whatsapp_id,
            "customer_name": "Asha Boutique",
            "message_id": "wamid.demo.001",
            "message": "Please order 3 Pure Cotton Saree",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["processed_count"] == 1
    msg = data["messages"][0]
    assert msg["ai_intent"] == "create_order"
    assert msg["created_order_id"] is not None

    # Stored in conversation_history (inbound + outbound)
    history = list(
        db_session.scalars(
            select(ConversationHistory).where(
                ConversationHistory.user_id == test_user.id
            )
        ).all()
    )
    assert len(history) == 2


def test_whatsapp_webhook_invalid_payload_returns_422(client: TestClient) -> None:
    resp = client.post("/api/webhooks/whatsapp", json={"unexpected": "field"})
    assert resp.status_code == 422
    assert resp.json()["code"] == 422


def test_razorpay_webhook_valid_signature_updates_payment_status(
    client: TestClient,
    db_session: Session,
    test_user: User,
    sample_lead: Lead,
    sample_product: Product,
) -> None:
    order = Order(
        lead_id=sample_lead.id,
        product_id=sample_product.id,
        quantity=2,
        unit_price=Decimal("950.00"),
        total_gst=Decimal("95.00"),
        grand_total=Decimal("1995.00"),
        status=OrderStatus.PENDING_APPROVAL,
    )
    db_session.add(order)
    db_session.flush()

    payment = Payment(
        order_id=order.id,
        razorpay_order_id="order_RZP_test_001",
        amount=Decimal("1995.00"),
        status=PaymentStatus.PENDING,
    )
    db_session.add(payment)
    db_session.commit()

    payload = {
        "event": "payment.captured",
        "payload": {
            "payment": {
                "entity": {
                    "id": "pay_RZP_test_001",
                    "order_id": "order_RZP_test_001",
                    "method": "upi",
                }
            }
        },
    }
    raw_body = json.dumps(payload).encode("utf-8")
    signature = hmac.new(
        settings.razorpay_webhook_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    resp = client.post(
        "/api/webhooks/razorpay",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Razorpay-Signature": signature,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["payment_status"] == "paid"
    assert body["order_status"] == "paid"
    assert body["fulfillment_triggered"] is True
    assert body["razorpay_payment_id"] == "pay_RZP_test_001"

    db_session.expire_all()
    refreshed_product = db_session.get(Product, sample_product.id)
    assert refreshed_product is not None
    assert refreshed_product.stock_qty == 48


def test_razorpay_webhook_invalid_signature_returns_400(client: TestClient) -> None:
    payload = {
        "event": "payment.captured",
        "payload": {
            "payment": {"entity": {"id": "pay_1", "order_id": "order_1"}}
        },
    }
    resp = client.post(
        "/api/webhooks/razorpay",
        json=payload,
        headers={"X-Razorpay-Signature": "invalid-signature"},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == 400


def test_razorpay_webhook_missing_signature_returns_400(client: TestClient) -> None:
    resp = client.post(
        "/api/webhooks/razorpay",
        json={"event": "payment.captured", "payload": {"x": 1}},
    )
    assert resp.status_code == 400
    assert resp.json()["code"] == 400


@pytest.mark.asyncio
async def test_retry_external_api_exponential_backoff() -> None:
    attempts = 0
    delays: list[float] = []

    @retry_external_api(
        "bhashini",
        max_retries=3,
        base_delay=0.1,
        backoff_factor=2.0,
        jitter=False,
    )
    async def flaky_call() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 4:
            raise ExternalAPIError("bhashini", "503 unavailable", status_code=503)
        return "translated"

    async def fake_sleep(seconds: float) -> None:
        delays.append(seconds)

    with patch("app.core.retry.asyncio.sleep", side_effect=fake_sleep):
        result = await flaky_call()

    assert result == "translated"
    assert attempts == 4
    assert delays == [0.1, 0.2, 0.4]


def test_ai_agent_check_stock_generate_quote_and_seed_script(
    client: TestClient,
    db_session: Session,
) -> None:
    from app.services.ai_agent import check_stock, generate_quote
    from seed import seed_database

    seed_database(db_session)
    # Verify idempotent second call does not fail
    seed_database(db_session)

    owner = db_session.scalar(
        select(User).where(User.whatsapp_id == "919820012345")
    )
    assert owner is not None

    stock_info = check_stock(
        db_session,
        user_id=owner.id,
        product_query="Basmati Rice",
    )
    assert stock_info["found"] is True
    assert stock_info["available_qty"] == 35

    quote = generate_quote(stock_info["product"], quantity=4)
    assert quote["subtotal"] == Decimal("2080.00")
    assert quote["total_gst"] == Decimal("104.00")
    assert quote["grand_total"] == Decimal("2184.00")

    # Quote inquiry via WhatsApp webhook triggers check_stock + generate_quote
    resp = client.post(
        "/api/webhooks/whatsapp",
        json={
            "from_number": "+919811122334",
            "to_number": owner.whatsapp_id,
            "customer_name": "Sharma Catering",
            "message": "Price for 4 Basmati Rice?",
        },
    )
    assert resp.status_code == 200
    assert resp.json()["messages"][0]["ai_intent"] == "product_inquiry"
    assert "2184.00" in resp.json()["messages"][0]["ai_reply"]

