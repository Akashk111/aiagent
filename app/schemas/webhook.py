"""Pydantic schemas for WhatsApp and Razorpay webhooks."""

from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models import OrderStatus, PaymentStatus


class WhatsAppWebhookPayload(BaseModel):
    """Inbound WhatsApp webhook payload (Meta Cloud API or simplified Postman JSON)."""

    model_config = ConfigDict(extra="allow")

    object: str | None = None
    entry: list[dict[str, Any]] | None = None
    from_number: str | None = Field(default=None, alias="from_number")
    from_: str | None = Field(default=None, alias="from")
    to_number: str | None = None
    business_whatsapp_id: str | None = None
    customer_name: str | None = None
    message: str | None = None
    text: str | None = None
    body: str | None = None
    message_id: str | None = None
    message_type: str | None = None

    @model_validator(mode="after")
    def validate_payload_shape(self) -> WhatsAppWebhookPayload:
        has_meta_entry = isinstance(self.entry, list) and len(self.entry) > 0
        has_sender = bool(self.from_number or self.from_)
        has_text = bool(self.message or self.text or self.body)
        if not has_meta_entry and not (has_sender and has_text):
            raise ValueError(
                "Provide either a non-empty Meta 'entry' list or both 'from_number' and 'message'."
            )
        return self


class ProcessedWhatsAppMessage(BaseModel):
    """Summary of a parsed and AI-processed WhatsApp message."""

    conversation_id: uuid.UUID
    lead_id: uuid.UUID
    whatsapp_number: str
    message_id: str | None
    content: str
    ai_intent: str
    ai_reply: str
    created_order_id: uuid.UUID | None = None


class WhatsAppWebhookResponse(BaseModel):
    """Response returned by the WhatsApp webhook handler."""

    status: str = "ok"
    processed_count: int
    messages: list[ProcessedWhatsAppMessage] = Field(default_factory=list)


class RazorpayWebhookPayload(BaseModel):
    """Razorpay webhook event schema (allows extra provider fields)."""

    model_config = ConfigDict(extra="allow")

    event: str = Field(..., min_length=1, examples=["payment.captured"])
    payload: dict[str, Any] = Field(..., min_length=1)


class RazorpayWebhookResponse(BaseModel):
    """Response returned after verifying and processing a Razorpay webhook."""

    status: str = "ok"
    event: str
    razorpay_order_id: str
    razorpay_payment_id: str | None = None
    payment_status: PaymentStatus
    order_id: uuid.UUID
    order_status: OrderStatus
    fulfillment_triggered: bool = False
