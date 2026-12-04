"""Seed script for the MSME AI Operations Copilot demo database.

Populates realistic Indian MSME sample data:
- 1 user (MSME business owner)
- 5 Indian products (Basmati Rice, Cotton Shirt, Cement, Toothpaste, Batteries)
  with INR pricing, HSN codes, and shop-appropriate stock quantities
- 3 WhatsApp leads
- 2 orders with INR + GST breakdowns (5% and 28% GST slabs)
- 2 Razorpay payment records and 2 audit log entries
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import (
    AuditAction,
    AuditLog,
    Lead,
    LeadStage,
    Order,
    OrderStatus,
    Payment,
    PaymentStatus,
    Product,
    User,
)


def seed_database(db: Session | None = None) -> None:
    """Insert initial Indian MSME demo records if the demo user does not exist."""
    owns_session = db is None
    session = db or SessionLocal()
    now = datetime.now(timezone.utc)

    try:
        existing_user = session.scalar(
            select(User).where(User.whatsapp_id == "919820012345")
        )
        if existing_user is not None:
            print("Seed data already present; skipping.")
            return

        # 1. User (1 Indian MSME shop owner)
        owner = User(
            whatsapp_id="919820012345",
            business_name="Bharat General & Kirana Mart, Pune",
            locale="hi",
            password_hash=hash_password(
                os.getenv("SEED_OWNER_PASSWORD", "AetherOps@123")
            ),
        )
        session.add(owner)
        session.flush()

        # 2. Products (5 Indian retail/wholesale items with HSN codes & INR prices)
        products = [
            Product(
                user_id=owner.id,
                name="Basmati Rice (5kg Pack)",
                sku="BGR-RIC-001",
                hsn_code="1006",  # 5% GST slab
                cost_price=Decimal("420.00"),
                sale_price=Decimal("520.00"),
                stock_qty=35,
                reorder_level=10,
                is_active=True,
            ),
            Product(
                user_id=owner.id,
                name="Cotton Shirt (Full Sleeve)",
                sku="BGR-SHT-002",
                hsn_code="6205",  # 5% GST slab (<= ₹1000)
                cost_price=Decimal("480.00"),
                sale_price=Decimal("750.00"),
                stock_qty=25,
                reorder_level=8,
                is_active=True,
            ),
            Product(
                user_id=owner.id,
                name="Cement (50kg Bag)",
                sku="BGR-CEM-003",
                hsn_code="2523",  # 28% GST slab
                cost_price=Decimal("310.00"),
                sale_price=Decimal("390.00"),
                stock_qty=60,
                reorder_level=15,
                is_active=True,
            ),
            Product(
                user_id=owner.id,
                name="Toothpaste (Herbal 200g)",
                sku="BGR-TP-004",
                hsn_code="3306",  # 18% GST slab (seeded low-stock for alerts)
                cost_price=Decimal("72.00"),
                sale_price=Decimal("110.00"),
                stock_qty=4,
                reorder_level=12,
                is_active=True,
            ),
            Product(
                user_id=owner.id,
                name="Batteries (AA Alkaline 10-Pack)",
                sku="BGR-BAT-005",
                hsn_code="8506",  # 18% GST slab
                cost_price=Decimal("135.00"),
                sale_price=Decimal("199.00"),
                stock_qty=25,
                reorder_level=10,
                is_active=True,
            ),
        ]
        session.add_all(products)
        session.flush()

        # 3. Leads (3 WhatsApp customer leads)
        leads = [
            Lead(
                user_id=owner.id,
                whatsapp_number="919811122334",
                customer_name="Sharma Tiffin & Catering, Pune",
                product_interest="Basmati Rice (5kg Pack)",
                stage=LeadStage.ORDERED,
                last_contact_at=now - timedelta(hours=2),
            ),
            Lead(
                user_id=owner.id,
                whatsapp_number="919876509876",
                customer_name="Patel Hardware & Builders, Nashik",
                product_interest="Cement (50kg Bag)",
                stage=LeadStage.QUOTED,
                last_contact_at=now - timedelta(hours=5),
            ),
            Lead(
                user_id=owner.id,
                whatsapp_number="919725044556",
                customer_name="Anjali Menswear, Kolhapur",
                product_interest="Cotton Shirt (Full Sleeve)",
                stage=LeadStage.NEW,
                last_contact_at=now - timedelta(days=1),
            ),
        ]
        session.add_all(leads)
        session.flush()

        # 4. Orders (2 orders: one confirmed, one pending_approval)
        # Order 1 (confirmed): 10 x Basmati Rice @ ₹520.00 = ₹5200.00 + 5% GST (₹260.00) = ₹5460.00
        qty_1 = 10
        unit_price_1 = products[0].sale_price
        subtotal_1 = unit_price_1 * qty_1
        gst_1 = (subtotal_1 * Decimal("0.05")).quantize(Decimal("0.01"))
        grand_total_1 = subtotal_1 + gst_1

        order_1 = Order(
            lead_id=leads[0].id,
            product_id=products[0].id,
            quantity=qty_1,
            unit_price=unit_price_1,
            total_gst=gst_1,
            grand_total=grand_total_1,
            status=OrderStatus.CONFIRMED,
            approved_by=owner.id,
            approved_at=now - timedelta(hours=3),
        )

        # Order 2: 5 x Cement @ ₹390.00 = ₹1950.00 + 28% GST (₹546.00) = ₹2496.00
        qty_2 = 5
        unit_price_2 = products[2].sale_price
        subtotal_2 = unit_price_2 * qty_2
        gst_2 = (subtotal_2 * Decimal("0.28")).quantize(Decimal("0.01"))
        grand_total_2 = subtotal_2 + gst_2

        order_2 = Order(
            lead_id=leads[1].id,
            product_id=products[2].id,
            quantity=qty_2,
            unit_price=unit_price_2,
            total_gst=gst_2,
            grand_total=grand_total_2,
            status=OrderStatus.PENDING_APPROVAL,
            approved_by=None,
            approved_at=None,
        )
        session.add_all([order_1, order_2])
        session.flush()

        # 5. Payments (matching Razorpay records)
        payments = [
            Payment(
                order_id=order_1.id,
                razorpay_order_id="order_RZP_demo_001",
                razorpay_payment_id=None,
                amount=order_1.grand_total,
                status=PaymentStatus.PENDING,
                paid_at=None,
                method=None,
            ),
            Payment(
                order_id=order_2.id,
                razorpay_order_id="order_RZP_demo_002",
                razorpay_payment_id=None,
                amount=order_2.grand_total,
                status=PaymentStatus.PENDING,
                paid_at=None,
                method=None,
            ),
        ]
        session.add_all(payments)

        # 6. Audit logs
        audit_logs = [
            AuditLog(
                table_name="orders",
                record_id=order_1.id,
                action=AuditAction.CREATE,
                old_value=None,
                new_value={
                    "status": OrderStatus.CONFIRMED.value,
                    "quantity": order_1.quantity,
                    "total_gst": str(order_1.total_gst),
                    "grand_total": str(order_1.grand_total),
                },
                changed_by=owner.id,
            ),
            AuditLog(
                table_name="orders",
                record_id=order_2.id,
                action=AuditAction.CREATE,
                old_value=None,
                new_value={
                    "status": OrderStatus.PENDING_APPROVAL.value,
                    "quantity": order_2.quantity,
                    "total_gst": str(order_2.total_gst),
                    "grand_total": str(order_2.grand_total),
                },
                changed_by=owner.id,
            ),
        ]
        session.add_all(audit_logs)
        session.commit()

        print(
            "Seeded 1 user, 5 Indian products (Basmati Rice, Cotton Shirt, Cement, "
            "Toothpaste, Batteries), 3 leads, 2 orders, 2 payments, and 2 audit logs."
        )
    finally:
        if owns_session:
            session.close()


if __name__ == "__main__":
    seed_database()
