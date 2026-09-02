"""
User profile endpoints — CRUD for persistent user profiles.
"""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.user_auth import get_current_user, clear_session_cookie
from app.core.auth import verify_password, hash_password
from app.models import User, UserProfile
from app.schemas import (
    UserProfileResponse, UserProfileUpdateRequest,
    UserResponse, PasswordChangeRequest, MatchResponse,
)
from app.services.profile_completeness import calculate_profile_completeness
from app.services.matching_service import MatchingService

router = APIRouter()


@router.get("", response_model=UserProfileResponse)
async def get_profile(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's profile."""
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    return profile


@router.put("", response_model=UserProfileResponse)
async def update_profile(
    data: UserProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user's profile."""
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    # Update only provided fields
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    await db.flush()
    await db.refresh(profile)

    return profile


@router.get("/completeness")
async def get_profile_completeness(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get profile completeness breakdown."""
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    profile_dict = {
        "interests": profile.interests or [],
        "date_of_birth": profile.date_of_birth,
        "state": profile.state,
        "district": profile.district,
        "education_level": profile.education_level,
        "education_stream": profile.education_stream,
        "category": profile.category,
        "employment_status": profile.employment_status,
        "has_business": profile.has_business,
        "business_stage": profile.business_stage,
        "business_industries": profile.business_industries or [],
        "business_capital": profile.business_capital,
    }

    return calculate_profile_completeness(profile_dict)


@router.post("/match", response_model=MatchResponse)
async def match_with_saved_profile(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Run matching using the user's saved profile."""
    from app.schemas import ProfileRequest

    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found. Please complete your profile first.",
        )

    # Convert persisted profile to ProfileRequest
    profile_request = ProfileRequest(
        interests=profile.interests or [],
        date_of_birth=profile.date_of_birth,
        state=profile.state,
        district=profile.district,
        education_level=profile.education_level,
        education_stream=profile.education_stream,
        category=profile.category,
        employment_status=profile.employment_status,
        has_business=profile.has_business,
        business_stage=profile.business_stage,
        business_industries=profile.business_industries or [],
        business_capital=profile.business_capital,
    )

    service = MatchingService(db)
    return await service.match_profile(profile_request)


@router.post("/change-password")
async def change_password(
    data: PasswordChangeRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change user password."""
    if data.new_password != data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="New passwords do not match",
        )

    if not verify_password(data.current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect",
        )

    user.hashed_password = hash_password(data.new_password)
    await db.flush()

    return {"message": "Password changed successfully"}


@router.delete("/account", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    response: Response,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete user account and all associated data."""
    # Delete profile first (FK constraint)
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user.id)
    )
    profile = result.scalar_one_or_none()
    if profile:
        await db.delete(profile)
        await db.flush()

    # Delete user
    await db.delete(user)
    await db.flush()

    # Clear session cookie
    clear_session_cookie(response)

    return None
