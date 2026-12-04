"""WhatsApp message parsing and AI copilot processing service."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import normalize_whatsapp_number
from app.crud.exceptions import ConflictError
from app.crud.lead import create_lead
from app.crud.order import create_order
from app.models import (
    ConversationHistory,
    Lead,
    LeadStage,
    MessageDirection,
    OrderStatus,
    Product,
    User,
)
from app.schemas.lead import LeadCreate
from app.schemas.order import OrderCreate
from app.schemas.webhook import ProcessedWhatsAppMessage

_ORDER_KEYWORDS = (
    "order",
    "book",
    "buy",
    "purchase",
    "confirm",
    "chahiye",
    "lena",
    "bhejo",
    "pack",
)
_INQUIRY_KEYWORDS = (
    "price",
    "rate",
    "cost",
    "kitne",
    "kitna",
    "bhav",
    "stock",
    "available",
    "catalog",
    "catalogue",
    "quote",
    "batao",
    "list",
)


@dataclass
class ParsedInboundMessage:
    """Normalized inbound WhatsApp message extracted from a webhook payload."""

    business_whatsapp_id: str | None
    from_number: str
    customer_name: str
    message_id: str | None
    message_type: str
    text: str
    raw_payload: dict[str, Any]


def parse_whatsapp_payload(payload: dict[str, Any]) -> list[ParsedInboundMessage]:
    """Parse both Meta WhatsApp Cloud API payloads and simplified Postman JSON."""
    messages: list[ParsedInboundMessage] = []

    # 1. Official Meta WhatsApp Cloud API format
    if "entry" in payload and isinstance(payload.get("entry"), list):
        for entry in payload["entry"]:
            for change in entry.get("changes", []):
                value = change.get("value", {})
                metadata = value.get("metadata", {})
                raw_to = metadata.get("display_phone_number")
                to_num = (
                    normalize_whatsapp_number(str(raw_to)) if raw_to else None
                )
                contacts_map = {
                    c.get("wa_id"): c.get("profile", {}).get("name")
                    for c in value.get("contacts", [])
                    if isinstance(c, dict)
                }
                for msg in value.get("messages", []):
                    raw_from = msg.get("from")
                    if not raw_from:
                        continue
                    from_num = normalize_whatsapp_number(str(raw_from))
                    msg_type = msg.get("type", "text")
                    if msg_type == "text":
                        text_body = msg.get("text", {}).get("body", "")
                    elif msg_type == "interactive":
                        interactive = msg.get("interactive", {})
                        reply = (
                            interactive.get("button_reply")
                            or interactive.get("list_reply")
                            or {}
                        )
                        text_body = reply.get("title", "") or str(msg_type)
                    else:
                        text_body = f"[{msg_type} message]"

                    if not text_body.strip():
                        continue
                    name = (
                        contacts_map.get(str(raw_from))
                        or contacts_map.get(from_num)
                        or f"Customer {from_num[-4:]}"
                    )
                    messages.append(
                        ParsedInboundMessage(
                            business_whatsapp_id=to_num,
                            from_number=from_num,
                            customer_name=name,
                            message_id=msg.get("id"),
                            message_type=msg_type,
                            text=text_body.strip(),
                            raw_payload=msg,
                        )
                    )
        return messages

    # 2. Simplified Postman-friendly payload
    raw_from = payload.get("from_number") or payload.get("from")
    raw_text = payload.get("message") or payload.get("text") or payload.get("body")
    if raw_from and raw_text:
        from_num = normalize_whatsapp_number(str(raw_from))
        raw_to = payload.get("to_number") or payload.get("business_whatsapp_id")
        to_num = normalize_whatsapp_number(str(raw_to)) if raw_to else None
        name = str(
            payload.get("customer_name") or f"Customer {from_num[-4:]}"
        ).strip()
        messages.append(
            ParsedInboundMessage(
                business_whatsapp_id=to_num,
                from_number=from_num,
                customer_name=name,
                message_id=payload.get("message_id"),
                message_type=str(payload.get("message_type") or "text"),
                text=str(raw_text).strip(),
                raw_payload=payload,
            )
        )

    return messages


def _match_product(products: list[Product], text: str) -> Product | None:
    """Match a catalog product by SKU or overlapping name tokens."""
    lowered = text.lower()
    for product in products:
        if product.sku.lower() in lowered:
            return product

    best_product: Product | None = None
    best_score = 0
    for product in products:
        tokens = [
            tok for tok in re.findall(r"[a-z0-9]+", product.name.lower()) if len(tok) > 2
        ]
        score = sum(1 for tok in tokens if tok in lowered)
        if score > best_score:
            best_score = score
            best_product = product

    return best_product if best_score >= 1 else None


def _extract_quantity(text: str) -> int | None:
    match = re.search(r"\b(\d{1,5})\b", text)
    if not match:
        return None
    qty = int(match.group(1))
    return qty if qty > 0 else None


def check_stock(
    db: Session,
    *,
    user_id: uuid.UUID,
    product_query: str,
) -> dict[str, Any]:
    """Look up active catalog inventory matching product_query for the AI agent."""
    products = list(
        db.scalars(
            select(Product)
            .where(Product.user_id == user_id, Product.is_active.is_(True))
            .order_by(Product.name.asc())
        ).all()
    )
    matched = _match_product(products, product_query)
    if matched is None:
        return {
            "found": False,
            "product": None,
            "available_qty": 0,
            "is_low_stock": False,
        }
    return {
        "found": True,
        "product": matched,
        "available_qty": matched.stock_qty,
        "is_low_stock": matched.stock_qty <= matched.reorder_level,
    }


def generate_quote(
    product: Product,
    *,
    quantity: int = 1,
    gst_rate: Decimal = Decimal("5.00"),
) -> dict[str, Any]:
    """Calculate an itemized INR quote with GST breakdown for WhatsApp replies."""
    subtotal = (product.sale_price * quantity).quantize(Decimal("0.01"))
    gst_amount = (subtotal * gst_rate / Decimal("100")).quantize(Decimal("0.01"))
    grand_total = (subtotal + gst_amount).quantize(Decimal("0.01"))
    return {
        "product_name": product.name,
        "sku": product.sku,
        "hsn_code": product.hsn_code,
        "quantity": quantity,
        "unit_price": product.sale_price,
        "subtotal": subtotal,
        "gst_rate": gst_rate,
        "total_gst": gst_amount,
        "grand_total": grand_total,
        "message": (
            f"{product.name} (SKU: {product.sku}, HSN: {product.hsn_code}) "
            f"- {quantity} x ₹{product.sale_price} = ₹{subtotal} + "
            f"{gst_rate}% GST (₹{gst_amount}) = ₹{grand_total}. "
            f"Available stock: {product.stock_qty}."
        ),
    }


def generate_quote_order(
    db: Session,
    *,
    user_id: uuid.UUID,
    lead_id: uuid.UUID,
    product_query: str,
    quantity: int,
    gst_rate: Decimal = Decimal("5.00"),
) -> tuple[dict[str, Any], Any]:
    """Generate a formal quote and persist a pending_approval order in the DB."""
    stock_info = check_stock(db, user_id=user_id, product_query=product_query)
    product: Product | None = stock_info["product"]
    if product is None:
        raise ValueError(f"No active product matching '{product_query}'.")

    quote = generate_quote(product, quantity=quantity, gst_rate=gst_rate)
    order = create_order(
        db,
        user_id=user_id,
        order_in=OrderCreate(
            lead_id=lead_id,
            product_id=product.id,
            quantity=quantity,
            gst_rate=gst_rate,
            status=OrderStatus.PENDING_APPROVAL,
        ),
    )
    return quote, order


def _maybe_llm_reply(
    user: User,
    customer_text: str,
    products: list[Product],
) -> str | None:
    """Generate an optional OpenAI reply when OPENAI_API_KEY is configured."""
    if not settings.openai_api_key:
        return None
    try:
        from openai import OpenAI

        catalog_lines = "\n".join(
            f"- {p.name} (SKU: {p.sku}, ₹{p.sale_price}, Stock: {p.stock_qty})"
            for p in products[:10]
        )
        client = OpenAI(api_key=settings.openai_api_key)
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=180,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"You are an AI WhatsApp sales assistant for {user.business_name}. "
                        f"Respond concisely in locale '{user.locale}'. Catalog:\n{catalog_lines}"
                    ),
                },
                {"role": "user", "content": customer_text},
            ],
        )
        return completion.choices[0].message.content
    except Exception:
        return None


def process_whatsapp_message(
    db: Session,
    *,
    user: User,
    parsed: ParsedInboundMessage,
) -> ProcessedWhatsAppMessage:
    """Store inbound message, update lead state, trigger AI agent, and log reply."""
    if parsed.message_id:
        existing = db.scalar(
            select(ConversationHistory).where(
                ConversationHistory.message_id == parsed.message_id
            )
        )
        if existing is not None:
            return ProcessedWhatsAppMessage(
                conversation_id=existing.id,
                lead_id=existing.lead_id or uuid.UUID(int=0),
                whatsapp_number=existing.whatsapp_number,
                message_id=existing.message_id,
                content=existing.content,
                ai_intent=existing.ai_intent or "duplicate",
                ai_reply=existing.ai_response or "",
                created_order_id=None,
            )

    # 1. Find or create Lead
    lead = db.scalar(
        select(Lead).where(
            Lead.user_id == user.id,
            Lead.whatsapp_number == parsed.from_number,
        )
    )
    if lead is None:
        lead = create_lead(
            db,
            user_id=user.id,
            lead_in=LeadCreate(
                whatsapp_number=parsed.from_number,
                customer_name=parsed.customer_name,
                product_interest=parsed.text[:200],
                stage=LeadStage.NEW,
            ),
        )
    else:
        lead.last_contact_at = datetime.now(timezone.utc)
        db.flush()

    # 2. Persist inbound message
    inbound = ConversationHistory(
        user_id=user.id,
        lead_id=lead.id,
        whatsapp_number=parsed.from_number,
        direction=MessageDirection.INBOUND,
        message_id=parsed.message_id,
        message_type=parsed.message_type,
        content=parsed.text,
        raw_payload=parsed.raw_payload,
    )
    db.add(inbound)
    db.flush()

    # 3. AI intent detection & catalog-aware action
    products = list(
        db.scalars(
            select(Product)
            .where(Product.user_id == user.id, Product.is_active.is_(True))
            .order_by(Product.name.asc())
        ).all()
    )
    stock_info = check_stock(db, user_id=user.id, product_query=parsed.text)
    matched_product: Product | None = stock_info["product"]
    lowered = parsed.text.lower()
    qty = _extract_quantity(parsed.text)
    created_order_id: uuid.UUID | None = None

    has_order_intent = any(word in lowered for word in _ORDER_KEYWORDS)
    has_inquiry_intent = any(word in lowered for word in _INQUIRY_KEYWORDS)

    if has_order_intent and matched_product and qty:
        try:
            order = create_order(
                db,
                user_id=user.id,
                order_in=OrderCreate(
                    lead_id=lead.id,
                    product_id=matched_product.id,
                    quantity=qty,
                    gst_rate=Decimal("5.00"),
                    status=OrderStatus.PENDING_APPROVAL,
                ),
            )
            created_order_id = order.id
            intent = "create_order"
            lead.product_interest = matched_product.name
            if lead.stage == LeadStage.NEW:
                lead.stage = LeadStage.QUOTED
            reply = (
                f"Namaste {lead.customer_name}! Your order request for {qty} x "
                f"{matched_product.name} (Total ₹{order.grand_total} incl. GST) "
                f"has been submitted for owner approval."
            )
        except ConflictError as exc:
            intent = "order_stock_shortage"
            reply = (
                f"Sorry {lead.customer_name}, {exc.detail} "
                f"Please let us know if you'd like a different quantity."
            )
    elif matched_product or has_inquiry_intent:
        intent = "product_inquiry"
        if matched_product:
            lead.product_interest = matched_product.name
            if lead.stage == LeadStage.NEW:
                lead.stage = LeadStage.QUOTED
            quote = generate_quote(matched_product, quantity=qty or 1)
            reply = f"{quote['message']} Reply with 'order <qty> {matched_product.sku}' to book!"
        elif products:
            catalog_summary = "; ".join(
                f"{p.name} (₹{p.sale_price})" for p in products[:3]
            )
            reply = (
                f"Namaste from {user.business_name}! Top items available: {catalog_summary}. "
                "Reply with product name and quantity to get a quote or order."
            )
        else:
            reply = (
                f"Namaste from {user.business_name}! Please share the product details you are looking for."
            )
    else:
        intent = "general_inquiry"
        reply = _maybe_llm_reply(user, parsed.text, products) or (
            f"Namaste {lead.customer_name}! Welcome to {user.business_name}. "
            "Ask about product prices, stock, or send '<qty> <product>' to place an order."
        )

    inbound.ai_intent = intent
    inbound.ai_response = reply

    outbound = ConversationHistory(
        user_id=user.id,
        lead_id=lead.id,
        whatsapp_number=parsed.from_number,
        direction=MessageDirection.OUTBOUND,
        message_type="text",
        content=reply,
        ai_intent=intent,
    )
    db.add(outbound)
    db.commit()
    db.refresh(inbound)

    return ProcessedWhatsAppMessage(
        conversation_id=inbound.id,
        lead_id=lead.id,
        whatsapp_number=parsed.from_number,
        message_id=parsed.message_id,
        content=parsed.text,
        ai_intent=intent,
        ai_reply=reply,
        created_order_id=created_order_id,
    )

