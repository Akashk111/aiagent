"""WhatsApp-friendly response formatting utilities (Step 4)."""

import re
from typing import Any, Dict, Optional

from language import LanguageCode

_GREETINGS: Dict[LanguageCode, str] = {
    "en": "Namaste!",
    "hi": "नमस्ते!",
    "hinglish": "Namaste ji!",
}

_GREETING_PREFIX_RE = re.compile(
    r"^(namaste|नमस्ते|hello|hi|hey|good morning|good afternoon|good evening|sorry|i'm sorry|माफ़|क्षमा)",
    re.IGNORECASE,
)


def _normalize_bullets(text: str) -> str:
    """Convert markdown `- ` or `* ` list items into readable WhatsApp `• ` bullets."""
    lines = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith(("- ", "* ")):
            lines.append(f"• {stripped[2:].strip()}")
        else:
            lines.append(stripped)
    return "\n".join(line for line in lines if line != "" or len(lines) > 1).strip()


def format_order_whatsapp(
    order: Dict[str, Any],
    language: LanguageCode = "en",
) -> str:
    """Format an order record into a concise, readable WhatsApp message."""
    greeting = _GREETINGS.get(language, _GREETINGS["en"])
    lines = [
        greeting,
        "*Order Details:*",
        f"• Order ID: {order.get('order_id', 'N/A')}",
        f"• Item: {order.get('item', 'N/A')} (Qty: {order.get('quantity', 'N/A')})",
        f"• Status: {order.get('status', 'N/A')}",
    ]
    if order.get("total_amount_inr") is not None:
        lines.append(f"• Total: ₹{order['total_amount_inr']}")
    if order.get("delivery_address"):
        lines.append(f"• Address: {order['delivery_address']}")
    return "\n".join(lines)


def format_payment_whatsapp(
    payment: Dict[str, Any],
    language: LanguageCode = "en",
) -> str:
    """Format a payment record into a concise, readable WhatsApp message."""
    greeting = _GREETINGS.get(language, _GREETINGS["en"])
    lines = [
        greeting,
        "*Payment Details:*",
        f"• Payment ID: {payment.get('payment_id', 'N/A')}",
        f"• Order ID: {payment.get('order_id', 'N/A')}",
        f"• Amount: ₹{payment.get('amount_inr', 'N/A')} ({payment.get('method', 'N/A')})",
        f"• Status: {payment.get('status', 'N/A')}",
    ]
    return "\n".join(lines)


def format_complaint_whatsapp(
    complaint: Dict[str, Any],
    language: LanguageCode = "en",
) -> str:
    """Format a complaint record into a concise, readable WhatsApp message."""
    greeting = _GREETINGS.get(language, _GREETINGS["en"])
    lines = [
        greeting,
        "*Complaint Registered:*",
        f"• Complaint ID: {complaint.get('complaint_id', 'N/A')}",
        f"• Status: {complaint.get('status', 'N/A')}",
    ]
    if complaint.get("order_id"):
        lines.append(f"• Order ID: {complaint['order_id']}")
    return "\n".join(lines)


def format_whatsapp_message(
    text: str,
    language: LanguageCode = "en",
    max_chars: int = 900,
    add_greeting: bool = True,
) -> str:
    """Format a reply to be short, scannable, and WhatsApp-ready."""
    cleaned = _normalize_bullets((text or "").strip())
    if not cleaned:
        return _GREETINGS.get(language, _GREETINGS["en"])

    if add_greeting and not _GREETING_PREFIX_RE.match(cleaned):
        greeting = _GREETINGS.get(language, _GREETINGS["en"])
        cleaned = f"{greeting} {cleaned}"

    if len(cleaned) > max_chars:
        cleaned = cleaned[: max_chars - 3].rstrip() + "..."

    return cleaned
