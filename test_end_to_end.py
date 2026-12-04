"""End-to-end verification script for the AI Operations Copilot backend.

Runs the full WhatsApp -> AI Quote -> Owner Approval -> Razorpay Payment ->
Order Paid -> Stock Deduction workflow against DATABASE_URL (default SQLite
`sqlite:///./copilot.db`).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid
from decimal import Decimal

os.environ.setdefault("DATABASE_URL", "sqlite:///./copilot.db")

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.main import app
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
from app.services.ai_agent import generate_quote_order


def run_end_to_end() -> None:
    client = TestClient(app)
    unique_suffix = uuid.uuid4().hex[:8]
    customer_phone = "+919899001122"
    customer_digits = "919899001122"
    whatsapp_msg_id = f"wamid.e2e.{unique_suffix}"
    message_text = "10 shirts size 32, rate?"

    with SessionLocal() as db:
        owner = db.scalar(select(User).order_by(User.created_at.asc()))
        assert owner is not None, "Seed user missing. Run 'python seed.py' first."

        shirt = db.scalar(
            select(Product).where(
                Product.user_id == owner.id,
                Product.name.ilike("%Cotton Shirt%"),
            )
        )
        assert shirt is not None, "Cotton Shirt product missing. Run 'python seed.py' first."
        initial_stock = shirt.stock_qty
        assert initial_stock >= 10, f"Insufficient initial stock ({initial_stock}) for test."
        owner_id = owner.id
        owner_wa = owner.whatsapp_id
        shirt_id = shirt.id

    # ------------------------------------------------------------------
    # 1. Simulate inbound WhatsApp message -> verify conversation_history
    # ------------------------------------------------------------------
    wa_resp = client.post(
        "/api/webhooks/whatsapp",
        json={
            "from_number": customer_phone,
            "to_number": owner_wa,
            "customer_name": "E2E Menswear Buyer",
            "message_id": whatsapp_msg_id,
            "message": message_text,
        },
    )
    assert wa_resp.status_code == 200, wa_resp.text
    wa_data = wa_resp.json()
    assert wa_data["processed_count"] == 1
    lead_id = uuid.UUID(wa_data["messages"][0]["lead_id"])

    with SessionLocal() as db:
        stored_msg = db.scalar(
            select(ConversationHistory).where(
                ConversationHistory.message_id == whatsapp_msg_id
            )
        )
        assert stored_msg is not None, "Inbound WhatsApp message not stored in conversation_history."
        assert stored_msg.content == message_text
        assert stored_msg.whatsapp_number == customer_digits

    # ------------------------------------------------------------------
    # 2. Generate quote via AI agent -> verify order is pending_approval
    # ------------------------------------------------------------------
    with SessionLocal() as db:
        quote, created_order = generate_quote_order(
            db,
            user_id=owner_id,
            lead_id=lead_id,
            product_query="shirt",
            quantity=10,
            gst_rate=Decimal("5.00"),
        )
        order_id = created_order.id

    with SessionLocal() as db:
        db_order = db.get(Order, order_id)
        assert db_order is not None, "Generated quote order not found in orders table."
        assert db_order.status == OrderStatus.PENDING_APPROVAL
        assert db_order.quantity == 10
        assert db_order.grand_total == quote["grand_total"]

    # ------------------------------------------------------------------
    # 3. Authenticate owner & approve quote via /api/approvals/{id}/approve
    # ------------------------------------------------------------------
    otp_resp = client.post("/api/auth/send-otp", json={"phone_number": owner_wa})
    assert otp_resp.status_code == 200, otp_resp.text
    otp_code = otp_resp.json()["mock_otp"]

    token_resp = client.post(
        "/api/auth/verify-otp",
        json={"phone_number": owner_wa, "otp": otp_code},
    )
    assert token_resp.status_code == 200, token_resp.text
    token = token_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    approve_resp = client.post(
        f"/api/approvals/{order_id}/approve",
        headers=auth_headers,
    )
    assert approve_resp.status_code == 200, approve_resp.text
    assert approve_resp.json()["order"]["status"] == "confirmed"

    # ------------------------------------------------------------------
    # 4. Trigger Razorpay webhook -> verify paid order, payment, & stock
    # ------------------------------------------------------------------
    rzp_order_id = f"order_RZP_e2e_{unique_suffix}"
    rzp_payment_id = f"pay_RZP_e2e_{unique_suffix}"
    rzp_payload = {
        "event": "payment.captured",
        "payload": {
            "payment": {
                "entity": {
                    "id": rzp_payment_id,
                    "order_id": rzp_order_id,
                    "method": "upi",
                    "notes": {"order_id": str(order_id)},
                }
            }
        },
    }
    raw_body = json.dumps(rzp_payload).encode("utf-8")
    signature = hmac.new(
        settings.razorpay_webhook_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    rzp_resp = client.post(
        "/api/webhooks/razorpay",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Razorpay-Signature": signature,
        },
    )
    assert rzp_resp.status_code == 200, rzp_resp.text
    rzp_data = rzp_resp.json()
    assert rzp_data["order_status"] == "paid"
    assert rzp_data["payment_status"] == "paid"

    with SessionLocal() as db:
        final_order = db.get(Order, order_id)
        assert final_order is not None
        assert final_order.status == OrderStatus.PAID

        final_payment = db.scalar(
            select(Payment).where(Payment.order_id == order_id)
        )
        assert final_payment is not None, "Payment record was not created."
        assert final_payment.status == PaymentStatus.PAID
        assert final_payment.razorpay_order_id == rzp_order_id
        assert final_payment.razorpay_payment_id == rzp_payment_id

        final_shirt = db.get(Product, shirt_id)
        assert final_shirt is not None
        assert final_shirt.stock_qty == initial_stock - 10, (
            f"Expected stock {initial_stock - 10}, got {final_shirt.stock_qty}"
        )

    print(
        "Quote generated -> Owner approved -> Payment received -> "
        "Order confirmed -> Stock updated "
        f"(order_id={order_id}, total=₹{quote['grand_total']}, "
        f"stock: {initial_stock} -> {initial_stock - 10})"
    )


if __name__ == "__main__":
    run_end_to_end()

