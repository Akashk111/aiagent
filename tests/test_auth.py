"""Authentication, JWT validation, user profile, and health check tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.security import (
    decode_access_token,
    hash_password,
    verify_password,
    verify_token,
)
from app.models import User


def test_health_check_connected(client: TestClient) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert body["database"] == "connected"
    assert "timestamp" in body


def test_send_otp_returns_200(client: TestClient) -> None:
    resp = client.post("/api/auth/send-otp", json={"phone_number": "9820012345"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["whatsapp_id"] == "919820012345"
    assert body["expires_in"] > 0
    assert body["mock_otp"] is not None
    assert len(body["mock_otp"]) == 6


def test_send_otp_invalid_phone_returns_422(client: TestClient) -> None:
    resp = client.post("/api/auth/send-otp", json={"phone_number": "123"})
    assert resp.status_code == 422
    body = resp.json()
    assert body["code"] == 422
    assert "details" in body


def test_verify_otp_returns_valid_jwt(client: TestClient) -> None:
    otp_resp = client.post(
        "/api/auth/send-otp",
        json={"phone_number": "+91 98111 22334"},
    )
    assert otp_resp.status_code == 200
    otp = otp_resp.json()["mock_otp"]

    verify_resp = client.post(
        "/api/auth/verify-otp",
        json={
            "phone_number": "+919811122334",
            "otp": otp,
            "business_name": "Kiran Kirana Store",
            "locale": "hi",
        },
    )
    assert verify_resp.status_code == 200
    data = verify_resp.json()
    assert data["token_type"] == "bearer"
    assert data["is_new_user"] is True
    assert data["user"]["business_name"] == "Kiran Kirana Store"

    claims = decode_access_token(data["access_token"])
    assert claims["sub"] == data["user"]["id"]
    assert claims["whatsapp_id"] == "919811122334"
    assert claims["type"] == "access"


def test_verify_otp_wrong_code_returns_401(client: TestClient) -> None:
    client.post("/api/auth/send-otp", json={"phone_number": "9811122334"})
    resp = client.post(
        "/api/auth/verify-otp",
        json={"phone_number": "9811122334", "otp": "000000"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == 401


def test_protected_route_without_token_returns_401(client: TestClient) -> None:
    resp = client.get("/api/users/me")
    assert resp.status_code == 401
    assert resp.json()["code"] == 401


def test_protected_route_with_invalid_token_returns_401(client: TestClient) -> None:
    resp = client.get(
        "/api/users/me",
        headers={"Authorization": "Bearer not-a-valid-jwt"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == 401


def test_protected_route_with_valid_token_returns_200(
    client: TestClient,
    test_user: User,
    auth_headers: dict[str, str],
) -> None:
    me_resp = client.get("/api/users/me", headers=auth_headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["id"] == str(test_user.id)

    update_resp = client.put(
        "/api/users/me",
        headers=auth_headers,
        json={"business_name": "Shree Ganesh Textiles", "locale": "gu"},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["business_name"] == "Shree Ganesh Textiles"
    assert update_resp.json()["locale"] == "gu"


def test_password_hashing_utilities() -> None:
    hashed = hash_password("SecurePass@99")
    assert hashed != "SecurePass@99"
    assert verify_password("SecurePass@99", hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_register_login_me_and_logout_flow(client: TestClient) -> None:
    # 1. Register new owner
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "whatsapp_id": "+919812345678",
            "business_name": "AetherOps Demo Store",
            "locale": "en",
            "password": "MyStrongPassword@1",
        },
    )
    assert reg_resp.status_code == 201
    reg_data = reg_resp.json()
    assert "password_hash" not in reg_data["user"]
    assert reg_data["user"]["whatsapp_id"] == "919812345678"

    # Duplicate register -> 409
    dup_resp = client.post(
        "/api/auth/register",
        json={
            "whatsapp_id": "9812345678",
            "business_name": "Duplicate",
            "password": "MyStrongPassword@1",
        },
    )
    assert dup_resp.status_code == 409

    # 2. Invalid password -> 401
    bad_login = client.post(
        "/api/auth/login",
        json={"whatsapp_id": "9812345678", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # 3. Valid login -> JWT + user
    login_resp = client.post(
        "/api/auth/login",
        json={"whatsapp_id": "9812345678", "password": "MyStrongPassword@1"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    payload = verify_token(token)
    assert payload["sub"] == reg_data["user"]["id"]

    # 4. Call /api/auth/me and protected business route
    headers = {"Authorization": f"Bearer {token}"}
    me_resp = client.get("/api/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["business_name"] == "AetherOps Demo Store"

    leads_resp = client.get("/api/leads", headers=headers)
    assert leads_resp.status_code == 200

    # 5. Logout revokes token server-side
    logout_resp = client.post("/api/auth/logout", json={"token": token})
    assert logout_resp.status_code == 200
    assert "logged out" in logout_resp.json()["message"].lower()

    # 6. Reusing logged-out token fails with 401
    revoked_me = client.get("/api/auth/me", headers=headers)
    assert revoked_me.status_code == 401
    revoked_leads = client.get("/api/leads", headers=headers)
    assert revoked_leads.status_code == 401

