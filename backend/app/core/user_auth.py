"""
Public user authentication — separate from admin auth.

Provides:
- Password hashing (bcrypt, same as admin)
- JWT tokens with distinct claims (subject prefix "user:")
- FastAPI dependencies for current user
- Session cookie support for SSR pages
"""

from datetime import datetime, timedelta
from typing import Optional
import uuid

from fastapi import Depends, HTTPException, Response, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.auth import pwd_context, create_access_token, decode_access_token

# ── Constants ──

USER_TOKEN_PREFIX = "user:"
COOKIE_NAME = "svatantra_session"
COOKIE_MAX_AGE = 60 * 60 * 24 * 7  # 7 days


# ── User authentication ──

async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    db: AsyncSession = Depends(get_db),
):
    """
    Resolve current public user from either:
    1. Authorization header (Bearer token) — for API calls
    2. Session cookie — for SSR pages
    """
    from app.models import User

    user_id = None

    # Try Bearer token first
    if credentials:
        try:
            payload = decode_access_token(credentials.credentials)
            sub = payload.get("sub", "")
            if sub.startswith(USER_TOKEN_PREFIX):
                user_id = uuid.UUID(sub[len(USER_TOKEN_PREFIX):])
        except HTTPException:
            pass

    # Try session cookie
    if user_id is None:
        token = request.cookies.get(COOKIE_NAME)
        if token:
            try:
                payload = decode_access_token(token)
                sub = payload.get("sub", "")
                if sub.startswith(USER_TOKEN_PREFIX):
                    user_id = uuid.UUID(sub[len(USER_TOKEN_PREFIX):])
            except HTTPException:
                pass

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return user


async def get_optional_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    db: AsyncSession = Depends(get_db),
):
    """Like get_current_user but returns None if not authenticated."""
    try:
        return await get_current_user(request, credentials, db)
    except HTTPException:
        return None


def create_user_token(user_id: uuid.UUID) -> str:
    """Create a JWT token for a public user."""
    return create_access_token(
        data={"sub": f"{USER_TOKEN_PREFIX}{str(user_id)}"},
        expires_delta=timedelta(days=7),
    )


def set_session_cookie(response: Response, token: str) -> None:
    """Set secure session cookie for SSR pages."""
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        samesite="lax",
        secure=settings.ENVIRONMENT == "production",
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    """Clear session cookie on logout."""
    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        samesite="lax",
        secure=settings.ENVIRONMENT == "production",
        path="/",
    )
