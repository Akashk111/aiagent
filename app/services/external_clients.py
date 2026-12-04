"""Retry-protected external API clients for WhatsApp, Razorpay, and Bhashini."""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.request
from typing import Any

from app.core.config import settings
from app.core.retry import ExternalAPIError, retry_external_api


def _request_json(
    service: str,
    url: str,
    *,
    method: str = "POST",
    headers: dict[str, str] | None = None,
    payload: dict[str, Any] | None = None,
    timeout: float = 10.0,
) -> dict[str, Any]:
    """Execute a JSON HTTP request and classify transient vs permanent errors."""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req_headers = {"Content-Type": "application/json", **(headers or {})}
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        retryable = exc.code == 429 or exc.code >= 500
        raise ExternalAPIError(
            service,
            f"HTTP {exc.code}: {body[:300]}",
            status_code=exc.code,
            retryable=retryable,
        ) from exc
    except urllib.error.URLError as exc:
        raise ExternalAPIError(
            service,
            f"Network error: {exc.reason}",
            retryable=True,
        ) from exc


@retry_external_api("whatsapp", max_retries=3, base_delay=0.5, backoff_factor=2.0)
def send_whatsapp_message(
    *,
    to_number: str,
    text: str,
    phone_number_id: str,
) -> dict[str, Any]:
    """Send an outbound WhatsApp text message via Meta Cloud API with retries."""
    if not settings.whatsapp_api_token:
        return {"status": "skipped", "reason": "WHATSAPP_API_TOKEN not configured"}

    url = f"https://graph.facebook.com/v20.0/{phone_number_id}/messages"
    return _request_json(
        "whatsapp",
        url,
        headers={"Authorization": f"Bearer {settings.whatsapp_api_token}"},
        payload={
            "messaging_product": "whatsapp",
            "to": to_number,
            "type": "text",
            "text": {"body": text},
        },
    )


@retry_external_api("razorpay", max_retries=3, base_delay=0.5, backoff_factor=2.0)
def create_razorpay_order(
    *,
    amount_paise: int,
    receipt: str,
    currency: str = "INR",
) -> dict[str, Any]:
    """Create a Razorpay order via REST API with retries."""
    if not (settings.razorpay_key_id and settings.razorpay_key_secret):
        return {"status": "skipped", "reason": "Razorpay credentials not configured"}

    token = base64.b64encode(
        f"{settings.razorpay_key_id}:{settings.razorpay_key_secret}".encode("utf-8")
    ).decode("ascii")
    return _request_json(
        "razorpay",
        "https://api.razorpay.com/v1/orders",
        headers={"Authorization": f"Basic {token}"},
        payload={
            "amount": amount_paise,
            "currency": currency,
            "receipt": receipt,
        },
    )


@retry_external_api("bhashini", max_retries=3, base_delay=0.5, backoff_factor=2.0)
def translate_with_bhashini(
    *,
    text: str,
    source_language: str = "en",
    target_language: str = "hi",
    service_id: str = "ai4bharat/indictrans-v2-all-gpu--t4",
) -> dict[str, Any]:
    """Translate text across Indian languages via Bhashini ULCA pipeline with retries."""
    if not settings.bhashini_api_key:
        return {
            "status": "skipped",
            "reason": "BHASHINI_API_KEY not configured",
            "translated_text": text,
        }

    return _request_json(
        "bhashini",
        "https://dhruva-api.bhashini.gov.in/services/inference/pipeline",
        headers={"Authorization": settings.bhashini_api_key},
        payload={
            "pipelineTasks": [
                {
                    "taskType": "translation",
                    "config": {
                        "language": {
                            "sourceLanguage": source_language,
                            "targetLanguage": target_language,
                        },
                        "serviceId": service_id,
                    },
                }
            ],
            "inputData": {"input": [{"source": text}]},
        },
    )

