"""HTTP middleware for JWT validation, rate limiting, and request timing."""

from __future__ import annotations

import math
import threading
import time
from collections import defaultdict, deque
from typing import Iterable

from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.core.exception_handlers import error_payload
from app.core.security import decode_access_token, extract_bearer_token

DEFAULT_PUBLIC_PATHS: tuple[str, ...] = (
    "/",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/api/health",
    "/api/auth/login",
    "/api/auth/register",
    "/api/auth/logout",
    "/api/auth/send-otp",
    "/api/auth/verify-otp",
    "/api/webhooks/whatsapp",
    "/api/webhooks/razorpay",
)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Per-IP sliding-window rate limiter for targeted API routes."""

    def __init__(
        self,
        app,
        *,
        path_prefix: str = "/api/webhooks/whatsapp",
        max_requests: int = 100,
        window_seconds: int = 60,
    ) -> None:
        super().__init__(app)
        self.path_prefix = path_prefix
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    @staticmethod
    def _client_ip(request: Request) -> str:
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        if request.client and request.client.host:
            return request.client.host
        return "unknown"

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        if (
            request.method == "OPTIONS"
            or not request.url.path.startswith(self.path_prefix)
        ):
            return await call_next(request)

        client_ip = self._client_ip(request)
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self._lock:
            bucket = self._hits[client_ip]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= self.max_requests:
                retry_after = max(1, math.ceil(self.window_seconds - (now - bucket[0])))
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content=error_payload(
                        f"Rate limit exceeded. Maximum {self.max_requests} requests per {self.window_seconds}s allowed.",
                        status.HTTP_429_TOO_MANY_REQUESTS,
                    ),
                    headers={
                        "Retry-After": str(retry_after),
                        "X-RateLimit-Limit": str(self.max_requests),
                        "X-RateLimit-Remaining": "0",
                    },
                )

            bucket.append(now)
            remaining = max(0, self.max_requests - len(bucket))

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response


class JWTAuthMiddleware(BaseHTTPMiddleware):
    """Validates Bearer JWT tokens on protected API routes and attaches user claims."""

    def __init__(
        self,
        app,
        public_paths: Iterable[str] = DEFAULT_PUBLIC_PATHS,
    ) -> None:
        super().__init__(app)
        self.public_paths = set(public_paths)

    def _is_public(self, path: str) -> bool:
        if path in self.public_paths:
            return True
        if path.startswith("/docs") or path.startswith("/redoc"):
            return True
        return False

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        start_time = time.perf_counter()
        request.state.user_id = None
        request.state.whatsapp_id = None

        if request.method != "OPTIONS" and request.url.path.startswith("/api"):
            token = extract_bearer_token(request.headers.get("Authorization"))
            is_public = self._is_public(request.url.path)

            if not is_public and not token:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content=error_payload(
                        "Missing or invalid Authorization header.",
                        status.HTTP_401_UNAUTHORIZED,
                    ),
                    headers={"WWW-Authenticate": "Bearer"},
                )

            if token:
                try:
                    payload = decode_access_token(token)
                    request.state.user_id = payload.get("sub")
                    request.state.whatsapp_id = payload.get("whatsapp_id")
                except HTTPException as exc:
                    if not is_public:
                        return JSONResponse(
                            status_code=exc.status_code,
                            content=error_payload(str(exc.detail), exc.status_code),
                            headers=exc.headers or {"WWW-Authenticate": "Bearer"},
                        )

        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.2f}"
        return response
