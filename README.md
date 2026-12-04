<<<<<<< HEAD
# AI Operations Copilot (MSME Backend)

WhatsApp-native AI Operations Copilot backend helping Indian micro-businesses automate lead capture, GST quoting, order approvals, inventory tracking, and Razorpay payment fulfillment.

## Tech Stack

- **API Framework**: Python 3.11+, FastAPI, Uvicorn, Pydantic v2
- **Database & ORM**: PostgreSQL 16 (or SQLite for local dev), SQLAlchemy 2.0, Alembic, `psycopg`
- **Auth & Security**: JWT (`PyJWT`), WhatsApp OTP auth, HMAC-SHA256 webhook verification, per-IP rate limiting
- **Performance & Caching**: Redis 7 (60s TTL on analytics), `GZipMiddleware`, B-tree indexes

## Getting Started

1. **Install dependencies**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. **Configure `DATABASE_URL` and environment variables**

```bash
cp .env.example .env
```

Set `DATABASE_URL` in `.env` or export it directly in your shell:

- **SQLite (quick local setup):**
  ```bash
  export DATABASE_URL="sqlite:///./copilot.db"
  ```
- **PostgreSQL (production / Docker):**
  ```bash
  export DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/msme_copilot"
  ```

3. **Run database migrations and seed sample Indian MSME data**

```bash
alembic upgrade head
python3 seed.py
```

4. **Start the FastAPI server**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. **Run the end-to-end workflow test**

```bash
DATABASE_URL="sqlite:///./copilot.db" python3 test_end_to_end.py
```

## Run with Docker Compose

```bash
cp .env.example .env
docker compose up --build -d
docker compose exec api python seed.py   # optional demo data
curl http://localhost:8000/api/health
```

To stop containers:

```bash
docker compose down
```

## API Documentation

Once the server is running:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON (Postman import)**: http://localhost:8000/openapi.json

## Environment Variables

| Variable | Description | Default / Example |
| --- | --- | --- |
| `APP_ENV` | Runtime environment (`development` / `production`) | `development` |
| `SQL_ECHO` | Log SQLAlchemy SQL statements when `true` | `false` |
| `CORS_ORIGINS` | Allowed CORS origins (comma-separated or JSON array) | `http://localhost:3000,http://localhost:5173` |
| `DATABASE_URL` | SQLAlchemy DB connection URL (PostgreSQL or SQLite) | `postgresql+psycopg://postgres:postgres@localhost:5432/msme_copilot` |
| `REDIS_URL` | Redis connection URL for analytics caching (optional) | `redis://localhost:6379/0` |
| `ANALYTICS_CACHE_TTL` | Cache TTL in seconds for analytics endpoints | `60` |
| `SECRET_KEY` | Secret key used to sign JWT access tokens | `replace-with-a-strong-random-32-plus-char-secret-key` |
| `ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT access token lifetime in minutes | `1440` |
| `OTP_EXPIRE_SECONDS` | WhatsApp OTP expiry duration in seconds | `300` |
| `MOCK_OTP_CODE` | Fixed dev OTP code (omit in production) | `123456` |
| `ANTHROPIC_API_KEY` | Anthropic API key for LLM agent workflows | `sk-ant-...` |
| `BHASHINI_API_KEY` | Bhashini API key for Indic language translation | `your-bhashini-inference-api-key` |
| `OPENAI_API_KEY` | Optional OpenAI key for conversational fallback replies | `sk-...` |
| `WHATSAPP_API_TOKEN` | Meta WhatsApp Cloud API Bearer token | `EAAG-...` |
| `WHATSAPP_VERIFY_TOKEN` | Meta webhook `hub.verify_token` challenge secret | `msme_copilot_verify_token` |
| `WHATSAPP_APP_SECRET` | Meta app secret for `X-Hub-Signature-256` verification | `your-meta-whatsapp-app-secret` |
| `WHATSAPP_WEBHOOK_RATE_LIMIT` | Max requests/minute per IP on `/api/webhooks/whatsapp` | `100` |
| `RAZORPAY_KEY_ID` | Razorpay API Key ID | `rzp_test_...` |
| `RAZORPAY_KEY_SECRET` | Razorpay API Key Secret | `your_razorpay_key_secret` |
| `RAZORPAY_WEBHOOK_SECRET` | Secret for `X-Razorpay-Signature` HMAC-SHA256 verification | `dev_razorpay_webhook_secret` |

## Running Tests

Install dev dependencies and run `pytest` with coverage:

```bash
pip install -r requirements-dev.txt
pytest --cov=app --cov-report=term-missing --cov-report=html
```

HTML coverage output is generated under `htmlcov/index.html`.

## Standard Error Responses

All error responses return `{ "error": "<message>", "code": <http_status> }`:

### `400 Bad Request` (Invalid Razorpay Webhook Signature / Business Rule Violation)

```json
{
  "error": "Invalid or missing X-Razorpay-Signature header.",
  "code": 400
}
```

### `401 Unauthorized` (Missing or Invalid JWT)

```json
{
  "error": "Missing or invalid Authorization header.",
  "code": 401
}
```

### `404 Not Found` (Unknown Route or Record)

```json
{
  "error": "Not Found",
  "code": 404
}
```

### `422 Unprocessable Entity` (Field-Level Validation Error)

```json
{
  "error": "Request validation failed",
  "code": 422,
  "details": [
    {
      "field": "body.phone_number",
      "message": "Field required",
      "type": "missing"
    }
  ]
}
```

### `429 Too Many Requests` (WhatsApp Webhook Rate Limit: 100 req/min/IP)

```json
{
  "error": "Rate limit exceeded. Maximum 100 requests per 60s allowed.",
  "code": 429
}
```

### `500 Internal Server Error`

```json
{
  "error": "Internal server error",
  "code": 500
}
```
=======
This is a [Next.js](https://nextjs.org) project bootstrapped with [`create-next-app`](https://nextjs.org/docs/app/api-reference/cli/create-next-app).

## Getting Started

First, run the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
# or
bun dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.
>>>>>>> df5d4df11940c159bc717a037f01f14a5481fe9a


---

## Member 3 — AI Operations Copilot Agent (Gemini, RAG, Tools & Multilingual)

- **Modules:** `agent.py`, `prompts.py`, `intent_classifier.py`, `rag.py`, `tools.py`, `approval.py`, `language.py`, `formatter.py`
- **Sample Data:** `data/catalog.txt`, `data/store_policies.txt`, `data/operations_data.json`
- **Tests (49 passing, no API key required):**
  ```bash
  pytest -v test_intent.py test_rag.py test_tools.py test_multilingual_whatsapp.py
  ```
- **Interactive CLI (requires `GOOGLE_API_KEY` in `.env`):**
  ```bash
  python3 agent.py
  ```
