"""CRUD, approval workflow, audit log, analytics, and CSV export tests."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Lead, Product


def test_product_crud_lifecycle(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    # Create
    create_resp = client.post(
        "/api/products",
        headers=auth_headers,
        json={
            "name": "Banarasi Silk Dupatta",
            "sku": "sgt-dup-003",
            "hsn_code": "5007",
            "cost_price": "420.00",
            "sale_price": "680.00",
            "stock_qty": 30,
            "reorder_level": 10,
            "is_active": True,
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    product_id = created["id"]
    assert created["sku"] == "SGT-DUP-003"
    assert created["is_low_stock"] is False

    # Duplicate SKU conflict -> 409
    dup_resp = client.post(
        "/api/products",
        headers=auth_headers,
        json={
            "name": "Duplicate SKU Item",
            "sku": "SGT-DUP-003",
            "hsn_code": "5007",
            "cost_price": "100.00",
            "sale_price": "150.00",
        },
    )
    assert dup_resp.status_code == 409

    # Read
    get_resp = client.get(f"/api/products/{product_id}", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Banarasi Silk Dupatta"

    # Update stock below reorder_level
    update_resp = client.put(
        f"/api/products/{product_id}",
        headers=auth_headers,
        json={"stock_qty": 5},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["stock_qty"] == 5
    assert update_resp.json()["is_low_stock"] is True

    # Delete
    del_resp = client.delete(f"/api/products/{product_id}", headers=auth_headers)
    assert del_resp.status_code == 204

    missing_resp = client.get(f"/api/products/{product_id}", headers=auth_headers)
    assert missing_resp.status_code == 404
    assert missing_resp.json()["code"] == 404


def test_low_stock_filter_returns_correct_products(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    client.post(
        "/api/products",
        headers=auth_headers,
        json={
            "name": "Healthy Stock Fabric",
            "sku": "FAB-OK-1",
            "hsn_code": "5208",
            "cost_price": "200.00",
            "sale_price": "350.00",
            "stock_qty": 40,
            "reorder_level": 10,
        },
    )
    client.post(
        "/api/products",
        headers=auth_headers,
        json={
            "name": "Low Stock Fabric",
            "sku": "FAB-LOW-1",
            "hsn_code": "5208",
            "cost_price": "200.00",
            "sale_price": "350.00",
            "stock_qty": 4,
            "reorder_level": 10,
        },
    )

    low_resp = client.get(
        "/api/products?low_stock=true&skip=0&limit=10",
        headers=auth_headers,
    )
    assert low_resp.status_code == 200
    data = low_resp.json()
    assert data["total"] == 1
    assert data["items"][0]["sku"] == "FAB-LOW-1"
    assert data["items"][0]["is_low_stock"] is True


def test_lead_crud_and_filtering(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    create_resp = client.post(
        "/api/leads",
        headers=auth_headers,
        json={
            "whatsapp_number": "9876509876",
            "customer_name": "Ramesh Vastra Kendra",
            "product_interest": "Kurti Set",
            "stage": "new",
        },
    )
    assert create_resp.status_code == 201
    lead_id = create_resp.json()["id"]

    list_resp = client.get(
        "/api/leads?stage=new&search=Ramesh&skip=0&limit=10",
        headers=auth_headers,
    )
    assert list_resp.status_code == 200
    assert list_resp.json()["total"] == 1

    put_resp = client.put(
        f"/api/leads/{lead_id}",
        headers=auth_headers,
        json={"stage": "quoted"},
    )
    assert put_resp.status_code == 200
    assert put_resp.json()["stage"] == "quoted"

    del_resp = client.delete(f"/api/leads/{lead_id}", headers=auth_headers)
    assert del_resp.status_code == 204


def test_order_create_approve_and_reject_workflows(
    client: TestClient,
    db_session: Session,
    auth_headers: dict[str, str],
    sample_lead: Lead,
    sample_product: Product,
) -> None:
    # 1. Create order (pending_approval)
    order_resp = client.post(
        "/api/orders",
        headers=auth_headers,
        json={
            "lead_id": str(sample_lead.id),
            "product_id": str(sample_product.id),
            "quantity": 10,
            "gst_rate": "5.00",
        },
    )
    assert order_resp.status_code == 201
    order_1 = order_resp.json()
    assert order_1["status"] == "pending_approval"
    assert order_1["grand_total"] == "9975.00"

    # Pending approvals queue should include it
    pending_resp = client.get("/api/approvals/pending", headers=auth_headers)
    assert pending_resp.status_code == 200
    assert pending_resp.json()["total"] == 1
    assert pending_resp.json()["items"][0]["stock_sufficient"] is True

    # 2. Approve via /api/approvals/{id}/approve -> stock 50 - 10 = 40
    approve_resp = client.post(
        f"/api/approvals/{order_1['id']}/approve",
        headers=auth_headers,
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["order"]["status"] == "confirmed"
    assert approve_resp.json()["remaining_stock_qty"] == 40

    # Transition confirmed -> paid -> delivered
    paid_resp = client.put(
        f"/api/orders/{order_1['id']}/status",
        headers=auth_headers,
        json={"status": "paid"},
    )
    assert paid_resp.status_code == 200
    assert paid_resp.json()["status"] == "paid"

    # 3. Create a second order and reject it via /api/orders/{id}/reject
    order_2_resp = client.post(
        "/api/orders",
        headers=auth_headers,
        json={
            "lead_id": str(sample_lead.id),
            "product_id": str(sample_product.id),
            "quantity": 5,
        },
    )
    assert order_2_resp.status_code == 201
    order_2_id = order_2_resp.json()["id"]

    reject_resp = client.put(
        f"/api/orders/{order_2_id}/reject",
        headers=auth_headers,
        json={"reason": "Customer cancelled"},
    )
    assert reject_resp.status_code == 200
    assert reject_resp.json()["status"] == "rejected"

    # Rejecting an already-paid order -> 409
    bad_reject = client.post(
        f"/api/approvals/{order_1['id']}/reject",
        headers=auth_headers,
    )
    assert bad_reject.status_code == 409

    # List orders with eager-loaded fields
    list_orders_resp = client.get("/api/orders?skip=0&limit=10", headers=auth_headers)
    assert list_orders_resp.status_code == 200
    assert list_orders_resp.json()["total"] == 2
    assert list_orders_resp.json()["items"][0]["customer_name"] == sample_lead.customer_name

    # Audit logs recorded
    audit_resp = client.get(f"/api/audit/orders/{order_1['id']}", headers=auth_headers)
    assert audit_resp.status_code == 200
    assert audit_resp.json()["total"] >= 2

    # Analytics & CSV exports work end-to-end
    assert client.get("/api/analytics/summary", headers=auth_headers).status_code == 200
    assert client.get("/api/analytics/sales-trend?days=7", headers=auth_headers).status_code == 200
    assert client.get("/api/analytics/top-products?limit=5", headers=auth_headers).status_code == 200
    assert client.get("/api/analytics/payment-status", headers=auth_headers).status_code == 200

    inv_csv = client.get("/api/export/inventory", headers=auth_headers)
    assert inv_csv.status_code == 200
    assert "text/csv" in inv_csv.headers["content-type"]
    assert "SGT-SAR-001" in inv_csv.text

    ord_csv = client.get("/api/export/orders", headers=auth_headers)
    assert ord_csv.status_code == 200
    assert str(order_1["id"]) in ord_csv.text


def test_order_missing_entity_returns_404(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    resp = client.get(f"/api/orders/{uuid.uuid4()}", headers=auth_headers)
    assert resp.status_code == 404
    assert resp.json()["code"] == 404

