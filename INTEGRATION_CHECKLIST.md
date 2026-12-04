# Hackathon Demo Integration Checklist

Use this checklist before and during the live demo to verify every end-to-end backend capability.

## Pre-Demo & Live Flow Checklist

- [ ] Docker compose starts all services (`db`, `redis`, `api`)
- [ ] WhatsApp webhook receives and stores messages in `conversation_history`
- [ ] AI agent can call `check_stock`, `create_order`, `generate_quote`
- [ ] Owner can approve/reject via `/api/approvals`
- [ ] Razorpay webhook updates payment status (`paid` / `failed` / `refunded`)
- [ ] Stock reduces on confirmed approval / confirmed payment
- [ ] Audit log records all changes (`create` / `update` / `delete`)
- [ ] Analytics endpoints return correct data (`/summary`, `/sales-trend`, `/top-products`, `/payment-status`)

---

## Step-by-Step Verification Commands

### 1. Start Services & Seed Demo Data
```bash
cp .env.example .env
docker compose up --build -d
docker compose exec api python seed.py
curl -s http://localhost:8000/api/health
```
Expected: `{"status":"healthy","database":"connected",...}`

### 2. Authenticate Owner & Get JWT
```bash
curl -s -X POST http://localhost:8000/api/auth/send-otp \
  -H "Content-Type: application/json" \
  -d '{"phone_number":"+919820012345"}'

curl -s -X POST http://localhost:8000/api/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"phone_number":"+919820012345","otp":"123456"}'
```
Copy `access_token` as `TOKEN`.

### 3. WhatsApp Webhook + AI Agent (`check_stock`, `generate_quote`, `create_order`)
```bash
# Quote inquiry (triggers check_stock + generate_quote)
curl -s -X POST http://localhost:8000/api/webhooks/whatsapp \
  -H "Content-Type: application/json" \
  -d '{"from_number":"+919811122334","to_number":"+919820012345","customer_name":"Sharma Catering","message":"Price for 5 Basmati Rice?"}'

# Order creation (triggers check_stock + create_order -> pending_approval)
curl -s -X POST http://localhost:8000/api/webhooks/whatsapp \
  -H "Content-Type: application/json" \
  -d '{"from_number":"+919811122334","to_number":"+919820012345","customer_name":"Sharma Catering","message":"Please order 2 Basmati Rice"}'
```

### 4. Owner Approval / Rejection Queue (`/api/approvals`)
```bash
curl -s http://localhost:8000/api/approvals/pending -H "Authorization: Bearer $TOKEN"
curl -s -X POST http://localhost:8000/api/approvals/<ORDER_ID>/approve -H "Authorization: Bearer $TOKEN"
```
Confirm `remaining_stock_qty` decreased.

### 5. Razorpay Webhook Signature Verification & Fulfillment
Compute `SIG` using `RAZORPAY_WEBHOOK_SECRET` (default `dev_razorpay_webhook_secret`):
```bash
BODY='{"event":"payment.captured","payload":{"payment":{"entity":{"id":"pay_demo_live_002","order_id":"order_RZP_demo_002","method":"upi"}}}}'
SIG=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac "dev_razorpay_webhook_secret" | awk '{print $2}')
curl -s -X POST http://localhost:8000/api/webhooks/razorpay \
  -H "Content-Type: application/json" \
  -H "X-Razorpay-Signature: $SIG" \
  -d "$BODY"
```
Confirm `payment_status: "paid"`, `order_status: "paid"`, `fulfillment_triggered: true`, and Cement `stock_qty` reduced from `60` to `55`.

### 6. Audit Logs & Analytics
```bash
curl -s http://localhost:8000/api/audit -H "Authorization: Bearer $TOKEN"
curl -s http://localhost:8000/api/analytics/summary -H "Authorization: Bearer $TOKEN"
curl -s http://localhost:8000/api/analytics/top-products -H "Authorization: Bearer $TOKEN"
curl -s http://localhost:8000/api/analytics/payment-status -H "Authorization: Bearer $TOKEN"
```

