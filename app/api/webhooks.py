"""Webhook endpoints for WhatsApp Cloud API and Razorpay."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.schemas.webhook import (
    RazorpayWebhookPayload,
    RazorpayWebhookResponse,
    WhatsAppWebhookPayload,
    WhatsAppWebhookResponse,
)
from app.services.webhooks import (
    handle_razorpay_webhook,
    handle_whatsapp_webhook,
    verify_razorpay_signature,
)

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


@router.get(
    "/whatsapp",
    summary="Verify WhatsApp webhook",
    description="Respond to Meta WhatsApp Cloud API webhook verification challenges using WHATSAPP_VERIFY_TOKEN.",
    responses={403: {"description": "Invalid verification token."}},
)
def verify_whatsapp_webhook(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_verify_token: str = Query(..., alias="hub.verify_token"),
    hub_challenge: str = Query(..., alias="hub.challenge"),
) -> Response:
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        return Response(content=hub_challenge, media_type="text/plain")
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Webhook verification token mismatch.",
    )


@router.post(
    "/whatsapp",
    response_model=WhatsAppWebhookResponse,
    summary="Receive WhatsApp messages",
    description=(
        "Rate-limited to 100 req/min per IP. Parses inbound WhatsApp messages (Meta Cloud API or "
        "simplified `{from_number, message, customer_name}`), validates via Pydantic, persists to "
        "`conversation_history`, and runs AI copilot processing."
    ),
    responses={
        400: {"description": "Malformed JSON payload."},
        401: {"description": "Invalid X-Hub-Signature-256 header."},
        404: {"description": "No MSME business user found to handle the message."},
        422: {"description": "Invalid WhatsApp webhook payload structure."},
        429: {"description": "Rate limit exceeded (100 requests/minute per IP)."},
    },
)
async def receive_whatsapp_webhook(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None, alias="X-Hub-Signature-256"),
    db: Session = Depends(get_db),
) -> WhatsAppWebhookResponse:
    raw_body = await request.body()
    try:
        raw_json: dict[str, Any] = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload.",
        ) from exc

    validated = WhatsAppWebhookPayload.model_validate(raw_json)
    return handle_whatsapp_webhook(
        db,
        raw_body=raw_body,
        payload=validated.model_dump(by_alias=True, exclude_none=True),
        signature_header=x_hub_signature_256,
    )


@router.post(
    "/razorpay",
    response_model=RazorpayWebhookResponse,
    summary="Receive Razorpay payment events",
    description=(
        "Verify the `X-Razorpay-Signature` HMAC-SHA256 header against `RAZORPAY_WEBHOOK_SECRET` "
        "(returns 400 if invalid), validate the payload, update payment status, and trigger order fulfillment."
    ),
    responses={
        400: {"description": "Invalid/missing X-Razorpay-Signature, malformed JSON, or missing order_id."},
        404: {"description": "Payment or associated order not found."},
        422: {"description": "Invalid Razorpay webhook payload structure."},
    },
)
async def receive_razorpay_webhook(
    request: Request,
    x_razorpay_signature: str | None = Header(default=None, alias="X-Razorpay-Signature"),
    db: Session = Depends(get_db),
) -> RazorpayWebhookResponse:
    raw_body = await request.body()
    if not verify_razorpay_signature(raw_body, x_razorpay_signature):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or missing X-Razorpay-Signature header.",
        )

    try:
        raw_json = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload.",
        ) from exc

    payload = RazorpayWebhookPayload.model_validate(raw_json)
    return handle_razorpay_webhook(
        db,
        raw_body=raw_body,
        payload=payload,
        signature_header=x_razorpay_signature,
    )
