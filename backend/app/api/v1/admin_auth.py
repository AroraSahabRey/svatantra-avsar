"""
Admin authentication routes — login, logout, current user, user management.
"""

import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import (
    hash_password, verify_password, create_access_token,
    get_current_admin, require_role, ROLE_ADMIN,
)
from app.core.database import get_db
from app.models import AdminUser
from app.services.audit_service import log_action, Actions

router = APIRouter(prefix="/admin/auth", tags=["admin-auth"])


# ── Schemas ──

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class AdminUserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None
    role: str = Field(default="reviewer", pattern="^(admin|editor|reviewer)$")

class AdminUserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[str] = Field(default=None, pattern="^(admin|editor|reviewer)$")
    is_active: Optional[bool] = None
    password: Optional[str] = Field(default=None, min_length=8)

class AdminUserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str]
    role: str
    is_active: bool
    last_login_at: Optional[str]
    created_at: str


# ── Login ──

@router.post("/login", response_model=LoginResponse)
async def admin_login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Authenticate an admin user and return a JWT token."""
    result = await db.execute(
        select(AdminUser).where(AdminUser.username == request.username)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    # Update last login
    user.last_login_at = datetime.utcnow()
    await db.flush()

    # Create token
    token = create_access_token(data={"sub": str(user.id), "role": user.role})

    # Audit log
    await log_action(
        db,
        admin_user_id=user.id,
        admin_username=user.username,
        action=Actions.ADMIN_LOGIN,
        resource_type="admin_user",
        resource_id=str(user.id),
        resource_name=user.username,
    )

    return LoginResponse(
        access_token=token,
        user={
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
        },
    )


# ── Current User ──

@router.get("/me")
async def get_me(current_user: AdminUser = Depends(get_current_admin)):
    """Get the current authenticated admin user."""
    return {
        "id": str(current_user.id),
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "last_login_at": current_user.last_login_at.isoformat() if current_user.last_login_at else None,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
    }


# ── User Management (ADMIN only) ──

@router.get("/users", response_model=List[AdminUserResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_role(ROLE_ADMIN)),
):
    """List all admin users. ADMIN only."""
    result = await db.execute(select(AdminUser).order_by(AdminUser.created_at.desc()))
    users = result.scalars().all()
    return [
        AdminUserResponse(
            id=str(u.id),
            username=u.username,
            email=u.email,
            full_name=u.full_name,
            role=u.role,
            is_active=u.is_active,
            last_login_at=u.last_login_at.isoformat() if u.last_login_at else None,
            created_at=u.created_at.isoformat() if u.created_at else None,
        )
        for u in users
    ]


@router.post("/users", response_model=AdminUserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: AdminUserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_role(ROLE_ADMIN)),
):
    """Create a new admin user. ADMIN only."""
    # Check uniqueness
    existing = await db.execute(
        select(AdminUser).where((AdminUser.username == data.username) | (AdminUser.email == data.email))
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists",
        )

    user = AdminUser(
        id=uuid.uuid4(),
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role=data.role,
        is_active=True,
    )
    db.add(user)
    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.ADMIN_CREATED,
        resource_type="admin_user",
        resource_id=str(user.id),
        resource_name=user.username,
        details={"role": user.role},
    )

    return AdminUserResponse(
        id=str(user.id),
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        last_login_at=None,
        created_at=user.created_at.isoformat() if user.created_at else None,
    )


@router.put("/users/{user_id}", response_model=AdminUserResponse)
async def update_user(
    user_id: str,
    data: AdminUserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_role(ROLE_ADMIN)),
):
    """Update an admin user. ADMIN only."""
    result = await db.execute(select(AdminUser).where(AdminUser.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if data.email is not None:
        user.email = data.email
    if data.full_name is not None:
        user.full_name = data.full_name
    if data.role is not None:
        user.role = data.role
    if data.is_active is not None:
        user.is_active = data.is_active
    if data.password is not None:
        user.hashed_password = hash_password(data.password)

    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.ADMIN_UPDATED,
        resource_type="admin_user",
        resource_id=str(user.id),
        resource_name=user.username,
        details={k: v for k, v in data.dict(exclude_unset=True).items() if k != "password"},
    )

    return AdminUserResponse(
        id=str(user.id),
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        last_login_at=user.last_login_at.isoformat() if user.last_login_at else None,
        created_at=user.created_at.isoformat() if user.created_at else None,
    )
