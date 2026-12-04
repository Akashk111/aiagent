"""Webhook signature verification and event processing for WhatsApp and Razorpay."""

from __future__ import annotations

import hashlib
import hmac
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.crud.audit import record_audit_log
from app.crud.exceptions import EntityNotFoundError
from app.crud.order import approve_order
from app.models import (
    AuditAction,
    ConversationHistory,
    Lead,
    LeadStage,
    MessageDirection,
    Order,
    OrderStatus,
    Payment,
    PaymentStatus,
    User,
)
from app.schemas.webhook import (
    RazorpayWebhookPayload,
    RazorpayWebhookResponse,
    WhatsAppWebhookResponse,
)
from app.services.ai_agent import parse_whatsapp_payload, process_whatsapp_message

_RAZORPAY_METHOD_MAP: dict[str, str] = {
    "upi": "UPI",
    "card": "Card",
    "netbanking": "Netbanking",
}


def verify_whatsapp_signature(raw_body: bytes, signature_header: str | None) -> bool:
    """Verify Meta X-Hub-Signature-256 HMAC-SHA256 signature when secret is configured."""
    if not settings.whatsapp_app_secret:
        return True
    if not signature_header or not signature_header.startswith("sha256="):
        return False

    expected_sig = hmac.new(
        settings.whatsapp_app_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    provided_sig = signature_header.split("=", 1)[1].strip()
    return hmac.compare_digest(expected_sig, provided_sig)


def verify_razorpay_signature(raw_body: bytes, signature_header: str | None) -> bool:
    """Verify Razorpay X-Razorpay-Signature HMAC-SHA256 signature."""
    if not signature_header:
        return False
    expected_sig = hmac.new(
        settings.razorpay_webhook_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected_sig, signature_header.strip())


def _resolve_business_user(db: Session, business_whatsapp_id: str | None) -> User:
    if business_whatsapp_id:
        user = db.scalar(
            select(User).where(User.whatsapp_id == business_whatsapp_id)
        )
        if user is not None:
            return user

    fallback_user = db.scalar(select(User).order_by(User.created_at.asc()))
    if fallback_user is None:
        raise EntityNotFoundError(
            "No MSME user configured to receive WhatsApp messages."
        )
    return fallback_user


def handle_whatsapp_webhook(
    db: Session,
    *,
    raw_body: bytes,
    payload: dict[str, Any],
    signature_header: str | None,
) -> WhatsAppWebhookResponse:
    """Verify optional Meta signature, parse messages, persist history, and trigger AI."""
    if not verify_whatsapp_signature(raw_body, signature_header):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid WhatsApp webhook signature.",
        )

    parsed_messages = parse_whatsapp_payload(payload)
    processed = []
    for parsed in parsed_messages:
        user = _resolve_business_user(db, parsed.business_whatsapp_id)
        processed.append(process_whatsapp_message(db, user=user, parsed=parsed))

    return WhatsAppWebhookResponse(
        processed_count=len(processed),
        messages=processed,
    )


def _extract_razorpay_entities(
    payload: RazorpayWebhookPayload,
) -> tuple[str, str | None, str | None, str | None]:
    """Extract (razorpay_order_id, razorpay_payment_id, normalized_method, internal_order_id)."""
    payment_entity = payload.payload.get("payment", {}).get("entity", {})
    order_entity = payload.payload.get("order", {}).get("entity", {})
    refund_entity = payload.payload.get("refund", {}).get("entity", {})

    rzp_order_id = (
        payment_entity.get("order_id")
        or order_entity.get("id")
        or payload.payload.get("razorpay_order_id")
    )
    rzp_payment_id = (
        payment_entity.get("id")
        or refund_entity.get("payment_id")
        or payload.payload.get("razorpay_payment_id")
    )
    raw_method = payment_entity.get("method")
    normalized_method = (
        _RAZORPAY_METHOD_MAP.get(str(raw_method).strip().lower())
        if raw_method
        else None
    )
    internal_order_id = (
        (payment_entity.get("notes") or {}).get("order_id")
        or (order_entity.get("notes") or {}).get("order_id")
        or payload.payload.get("internal_order_id")
    )

    if not rzp_order_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Webhook payload missing Razorpay order_id.",
        )
    return (
        str(rzp_order_id),
        str(rzp_payment_id) if rzp_payment_id else None,
        normalized_method,
        str(internal_order_id) if internal_order_id else None,
    )


def handle_razorpay_webhook(
    db: Session,
    *,
    raw_body: bytes,
    payload: RazorpayWebhookPayload,
    signature_header: str | None,
) -> RazorpayWebhookResponse:
    """Verify Razorpay signature, update payment status, and trigger order fulfillment."""
    if not verify_razorpay_signature(raw_body, signature_header):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or missing X-Razorpay-Signature header.",
        )

    rzp_order_id, rzp_payment_id, method, internal_order_id = _extract_razorpay_entities(payload)
    payment = db.scalar(
        select(Payment).where(Payment.razorpay_order_id == rzp_order_id)
    )
    if payment is None and internal_order_id:
        try:
            order_uuid = uuid.UUID(internal_order_id)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid internal order_id in Razorpay webhook notes.",
            ) from exc
        linked_order = db.get(Order, order_uuid)
        if linked_order is not None:
            payment = Payment(
                order_id=linked_order.id,
                razorpay_order_id=rzp_order_id,
                amount=linked_order.grand_total,
                status=PaymentStatus.PENDING,
            )
            db.add(payment)
            db.flush()

    if payment is None:
        raise EntityNotFoundError(
            f"Payment record for Razorpay order '{rzp_order_id}' not found."
        )

    order = db.get(Order, payment.order_id)
    if order is None:
        raise EntityNotFoundError("Associated order not found.")
    lead = db.get(Lead, order.lead_id)
    if lead is None:
        raise EntityNotFoundError("Associated lead not found.")

    old_payment_status = payment.status
    fulfillment_triggered = False

    if payload.event in {"payment.captured", "order.paid"}:
        if rzp_payment_id:
            payment.razorpay_payment_id = rzp_payment_id
        if method:
            payment.method = method
        payment.status = PaymentStatus.PAID
        payment.paid_at = payment.paid_at or datetime.now(timezone.utc)

        if order.status in {OrderStatus.DRAFT, OrderStatus.PENDING_APPROVAL}:
            order = approve_order(db, user_id=lead.user_id, order_id=order.id)
        if order.status == OrderStatus.CONFIRMED:
            order.status = OrderStatus.PAID
            fulfillment_triggered = True
        elif order.status == OrderStatus.PAID:
            fulfillment_triggered = True

        if lead.stage != LeadStage.ORDERED:
            lead.stage = LeadStage.ORDERED

        if fulfillment_triggered and old_payment_status != PaymentStatus.PAID:
            db.add(
                ConversationHistory(
                    user_id=lead.user_id,
                    lead_id=lead.id,
                    whatsapp_number=lead.whatsapp_number,
                    direction=MessageDirection.OUTBOUND,
                    message_type="text",
                    content=(
                        f"Payment of ₹{payment.amount} received via {payment.method or 'Razorpay'}. "
                        f"Your order is confirmed and queued for dispatch!"
                    ),
                    ai_intent="payment_confirmation",
                )
            )

    elif payload.event == "payment.failed":
        if rzp_payment_id:
            payment.razorpay_payment_id = rzp_payment_id
        if method:
            payment.method = method
        payment.status = PaymentStatus.FAILED

    elif payload.event in {"refund.created", "payment.refunded"}:
        payment.status = PaymentStatus.REFUNDED

    record_audit_log(
        db,
        table_name="payments",
        record_id=payment.id,
        action=AuditAction.UPDATE,
        changed_by=lead.user_id,
        old_value={"status": old_payment_status},
        new_value={
            "event": payload.event,
            "status": payment.status,
            "razorpay_payment_id": payment.razorpay_payment_id,
            "method": payment.method,
            "fulfillment_triggered": fulfillment_triggered,
        },
    )
    db.commit()
    db.refresh(payment)
    db.refresh(order)

    return RazorpayWebhookResponse(
        event=payload.event,
        razorpay_order_id=payment.razorpay_order_id,
        razorpay_payment_id=payment.razorpay_payment_id,
        payment_status=payment.status,
        order_id=order.id,
        order_status=order.status,
        fulfillment_triggered=fulfillment_triggered,
    )
