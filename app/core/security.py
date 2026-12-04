"""Password hashing, WhatsApp OTP, JWT creation/verification, and token revocation."""

from __future__ import annotations

import hashlib
import hmac
import inspect
import re
import secrets
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import Any, Callable, overload

import bcrypt
from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt

from app.core.config import settings

_PHONE_DIGITS_RE = re.compile(r"^\d{10,15}$")


def normalize_whatsapp_number(raw_phone: str) -> str:
    """Normalize an Indian/international phone number to digits-only WhatsApp ID."""
    cleaned = re.sub(r"[\s\-\(\)\+]", "", raw_phone.strip())
    if not _PHONE_DIGITS_RE.match(cleaned):
        raise ValueError(
            "Phone number must contain 10 to 15 digits (e.g. +919820012345)."
        )
    if len(cleaned) == 10 and cleaned[0] in {"6", "7", "8", "9"}:
        return f"91{cleaned}"
    return cleaned


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        raise ValueError("Password must be at most 72 bytes.")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    if not plain_password or not hashed_password:
        return False
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except ValueError:
        return False


@dataclass
class _OTPRecord:
    otp_hash: str
    expires_at: datetime
    attempts: int = 0


class MockOTPStore:
    """Thread-safe in-memory OTP store for development and testing."""

    def __init__(self, ttl_seconds: int = 300, max_attempts: int = 5) -> None:
        self._ttl_seconds = ttl_seconds
        self._max_attempts = max_attempts
        self._records: dict[str, _OTPRecord] = {}
        self._lock = threading.Lock()

    @staticmethod
    def _hash_otp(whatsapp_id: str, otp: str) -> str:
        payload = f"{whatsapp_id}:{otp}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def issue(self, whatsapp_id: str) -> tuple[str, int]:
        """Generate and store a 6-digit OTP; returns (otp, expires_in_seconds)."""
        if settings.app_env != "production" and settings.mock_otp_code:
            otp = settings.mock_otp_code
        else:
            otp = f"{secrets.randbelow(1_000_000):06d}"

        expires_at = datetime.now(timezone.utc) + timedelta(seconds=self._ttl_seconds)
        record = _OTPRecord(
            otp_hash=self._hash_otp(whatsapp_id, otp),
            expires_at=expires_at,
        )
        with self._lock:
            self._records[whatsapp_id] = record
        return otp, self._ttl_seconds

    def verify(self, whatsapp_id: str, otp: str) -> bool:
        """Verify an OTP for whatsapp_id, consuming it on success."""
        now = datetime.now(timezone.utc)
        with self._lock:
            record = self._records.get(whatsapp_id)
            if record is None:
                return False
            if now > record.expires_at:
                del self._records[whatsapp_id]
                return False
            if record.attempts >= self._max_attempts:
                del self._records[whatsapp_id]
                return False

            expected_hash = self._hash_otp(whatsapp_id, otp.strip())
            if hmac.compare_digest(record.otp_hash, expected_hash):
                del self._records[whatsapp_id]
                return True

            record.attempts += 1
            if record.attempts >= self._max_attempts:
                del self._records[whatsapp_id]
            return False


class TokenBlocklist:
    """Thread-safe server-side JWT blocklist for logout invalidation."""

    def __init__(self) -> None:
        self._revoked: dict[str, int] = {}
        self._lock = threading.Lock()

    @staticmethod
    def _digest(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def _prune(self, now_ts: int) -> None:
        expired = [k for k, exp in self._revoked.items() if exp <= now_ts]
        for key in expired:
            del self._revoked[key]

    def revoke(self, token: str, exp_timestamp: int | None = None) -> None:
        """Invalidate a token until its expiration time."""
        now_ts = int(datetime.now(timezone.utc).timestamp())
        exp = exp_timestamp or (now_ts + settings.access_token_expire_minutes * 60)
        with self._lock:
            self._prune(now_ts)
            self._revoked[self._digest(token)] = exp

    def is_revoked(self, token: str) -> bool:
        """Check whether a token has been revoked via logout."""
        now_ts = int(datetime.now(timezone.utc).timestamp())
        digest = self._digest(token)
        with self._lock:
            self._prune(now_ts)
            return digest in self._revoked

    def clear(self) -> None:
        """Clear all revoked tokens (useful for test isolation)."""
        with self._lock:
            self._revoked.clear()


otp_store = MockOTPStore(ttl_seconds=settings.otp_expire_seconds)
token_blocklist = TokenBlocklist()


@overload
def create_access_token(
    data: dict[str, Any],
    *,
    expires_delta: timedelta | None = None,
) -> str: ...


@overload
def create_access_token(
    user_id: uuid.UUID,
    whatsapp_id: str,
    expires_delta: timedelta | None = None,
) -> tuple[str, int]: ...


def create_access_token(
    data: dict[str, Any] | uuid.UUID | None = None,
    whatsapp_id: str | None = None,
    expires_delta: timedelta | None = None,
    *,
    user_id: uuid.UUID | None = None,
) -> str | tuple[str, int]:
    """Create a signed JWT access token.

    Accepts `create_access_token(data: dict, expires_delta=...) -> str`, and also
    preserves legacy `create_access_token(user_id=..., whatsapp_id=...) -> (token, expires_in)`.
    """
    now = datetime.now(timezone.utc)
    delta = expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    expire = now + delta

    if isinstance(data, dict):
        to_encode = {
            **data,
            "type": data.get("type", "access"),
            "jti": data.get("jti", str(uuid.uuid4())),
            "iat": int(now.timestamp()),
            "exp": int(expire.timestamp()),
        }
        return jwt.encode(
            to_encode,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )

    resolved_user_id = user_id if user_id is not None else data
    if resolved_user_id is None or whatsapp_id is None:
        raise ValueError("Either data dict or (user_id, whatsapp_id) is required.")
    to_encode = {
        "sub": str(resolved_user_id),
        "whatsapp_id": whatsapp_id,
        "type": "access",
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    token = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    return token, int(delta.total_seconds())


def verify_token(token: str) -> dict[str, Any]:
    """Verify a JWT access token, checking signature, expiry, and revocation blocklist."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate authentication credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token or token_blocklist.is_revoked(token):
        raise credentials_exception

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except JWTError as exc:
        raise credentials_exception from exc

    if payload.get("type") != "access" or not payload.get("sub"):
        raise credentials_exception
    return payload


decode_access_token = verify_token


def extract_bearer_token(authorization: str | None) -> str | None:
    """Extract the raw token from an Authorization: Bearer <token> header."""
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        return None
    return token.strip()


def require_auth(func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator enforcing JWT authentication on FastAPI route handlers."""
    from app.core.deps import get_current_user

    sig = inspect.signature(func)
    has_current_user_dep = "current_user" in sig.parameters

    def _ensure_authenticated(kwargs: dict[str, Any]) -> None:
        auth_user = kwargs.get("current_user") or kwargs.pop("_auth_user", None)
        if auth_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required.",
                headers={"WWW-Authenticate": "Bearer"},
            )

    if inspect.iscoroutinefunction(func):

        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            _ensure_authenticated(kwargs)
            return await func(*args, **kwargs)

        wrapper: Callable[..., Any] = async_wrapper
    else:

        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            _ensure_authenticated(kwargs)
            return func(*args, **kwargs)

        wrapper = sync_wrapper

    if not has_current_user_dep:
        params = list(sig.parameters.values())
        params.append(
            inspect.Parameter(
                "_auth_user",
                kind=inspect.Parameter.KEYWORD_ONLY,
                default=Depends(get_current_user),
            )
        )
        wrapper.__signature__ = sig.replace(parameters=params)  # type: ignore[attr-defined]
    else:
        wrapper.__signature__ = sig  # type: ignore[attr-defined]

    return wrapper


# Backward-compatible re-export after verify_token is defined
from app.core.deps import get_current_user  # noqa: E402, F401
