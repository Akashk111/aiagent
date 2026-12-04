"""Authentication endpoints: password login, registration, logout, /me, and WhatsApp OTP."""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Body, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.security import (
    create_access_token,
    extract_bearer_token,
    otp_store,
    token_blocklist,
    verify_token,
)
from app.crud.user import authenticate_user, get_or_create_user, register_user
from app.models import User
from app.schemas.auth import (
    SendOTPRequest,
    SendOTPResponse,
    TokenResponse,
    VerifyOTPRequest,
)
from app.schemas.token import (
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
)
from app.schemas.user import UserRegister, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=LoginResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register an MSME owner account",
    description="Create a new MSME owner account with a bcrypt-hashed password and return a JWT access token.",
    responses={409: {"description": "WhatsApp ID already registered."}},
)
def register(
    payload: UserRegister,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Register a new user and issue an access token."""
    user = register_user(db, payload)
    expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": str(user.id), "whatsapp_id": user.whatsapp_id},
        expires_delta=expires_delta,
    )
    return LoginResponse(
        access_token=access_token,
        expires_in=int(expires_delta.total_seconds()),
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Login with WhatsApp ID and password",
    description="Verify user credentials against the stored bcrypt password hash and return a signed JWT access token.",
    responses={401: {"description": "Invalid WhatsApp ID or password."}},
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Authenticate an MSME owner with whatsapp_id and password."""
    user = authenticate_user(
        db,
        whatsapp_id=payload.whatsapp_id,
        password=payload.password,
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid whatsapp_id or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": str(user.id), "whatsapp_id": user.whatsapp_id},
        expires_delta=expires_delta,
    )
    return LoginResponse(
        access_token=access_token,
        expires_in=int(expires_delta.total_seconds()),
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/logout",
    response_model=LogoutResponse,
    summary="Logout and revoke JWT",
    description="Revoke the supplied JWT access token server-side (via body `{token}` or `Authorization: Bearer` header).",
)
def logout(
    payload: LogoutRequest | None = Body(default=None),
    authorization: str | None = Header(default=None),
) -> LogoutResponse:
    """Invalidate the caller's token server-side on logout."""
    raw_token = (
        (payload.token if payload and payload.token else None)
        or extract_bearer_token(authorization)
    )
    if raw_token:
        try:
            claims = verify_token(raw_token)
            token_blocklist.revoke(raw_token, exp_timestamp=claims.get("exp"))
        except HTTPException:
            # Already expired/invalid/revoked; logout remains idempotent
            pass
    return LogoutResponse(message="Successfully logged out.")


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get authenticated user profile",
    description="Validate the Bearer JWT in the Authorization header and return the current user profile.",
    responses={401: {"description": "Missing, invalid, or revoked JWT."}},
)
def read_auth_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Return the authenticated user's profile."""
    return UserResponse.model_validate(current_user)


@router.post(
    "/send-otp",
    response_model=SendOTPResponse,
    summary="Send WhatsApp OTP",
    description="Normalize the Indian/international phone number and issue a mock WhatsApp OTP (returned in `mock_otp` outside production).",
)
def send_otp(payload: SendOTPRequest) -> SendOTPResponse:
    """Generate and dispatch a mock WhatsApp OTP for the given phone number."""
    otp, expires_in = otp_store.issue(payload.phone_number)
    return SendOTPResponse(
        message="OTP sent via WhatsApp.",
        whatsapp_id=payload.phone_number,
        expires_in=expires_in,
        mock_otp=otp if settings.app_env != "production" else None,
    )


@router.post(
    "/verify-otp",
    response_model=TokenResponse,
    summary="Verify OTP and issue JWT",
    description="Verify the WhatsApp OTP, register or load the MSME user, and return a Bearer JWT access token.",
    responses={401: {"description": "Invalid or expired OTP."}},
)
def verify_otp(
    payload: VerifyOTPRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Verify the WhatsApp OTP and issue a signed JWT access token."""
    if not otp_store.verify(payload.phone_number, payload.otp):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired OTP.",
        )

    user, is_new_user = get_or_create_user(
        db=db,
        whatsapp_id=payload.phone_number,
        business_name=payload.business_name,
        locale=payload.locale,
    )
    access_token, expires_in = create_access_token(
        user.id,
        user.whatsapp_id,
    )
    return TokenResponse(
        access_token=access_token,
        expires_in=expires_in,
        is_new_user=is_new_user,
        user=UserResponse.model_validate(user),
    )
