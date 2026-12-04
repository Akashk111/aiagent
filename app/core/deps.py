"""FastAPI authentication dependencies (OAuth2 Bearer + get_current_user)."""

from __future__ import annotations

import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verify_token
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def get_current_user(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Validate the Bearer JWT and return the authenticated User from the database."""
    from app.crud.user import get_user_by_id

    auth_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user_id_str = getattr(request.state, "user_id", None)
    if not user_id_str:
        if not token:
            raise auth_error
        payload = verify_token(token)
        user_id_str = payload.get("sub")

    try:
        user_uuid = uuid.UUID(str(user_id_str))
    except ValueError as exc:
        raise auth_error from exc

    user = get_user_by_id(db, user_uuid)
    if user is None:
        raise auth_error
    return user
