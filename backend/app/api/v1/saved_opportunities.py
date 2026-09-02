"""
Saved opportunities — save, unsave, list, check, with pagination and status.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.user_auth import get_current_user
from app.models import User, SavedOpportunity, Opportunity, OpportunityCategory
from app.schemas import (
    SavedOpportunityResponse, SavedOpportunitiesListResponse,
)
from app.services.deadline_service import classify_deadline, get_deadline_badge_class

router = APIRouter()


async def _enrich_saved(saved_list: list, db: AsyncSession) -> list:
    """Add deadline state and staleness info to saved items."""
    enriched = []
    for item in saved_list:
        opp = item.opportunity
        deadline_state = "date_unknown"
        deadline_label = "Deadline unavailable"
        if opp:
            state = classify_deadline(
                opp.application_opening_date,
                opp.application_closing_date,
                opp.exam_date,
            )
            deadline_state = state["status"]
            deadline_label = state.get("label", "Deadline unavailable")

        enriched.append({
            "id": item.id,
            "opportunity_id": item.opportunity_id,
            "created_at": item.created_at,
            "updated_at": item.updated_at,
            "opportunity": opp,
            "deadline_state": deadline_state,
            "deadline_label": deadline_label,
            "opp_updated_at": opp.updated_at if opp else None,
            "saved_after_update": (
                opp.updated_at > item.created_at
                if opp and opp.updated_at and item.created_at
                else False
            ),
        })
    return enriched


@router.post("/{opportunity_id}")
async def save_opportunity(
    opportunity_id: str,
    response: Response,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save an opportunity. Idempotent — saving twice returns existing save."""
    try:
        opp_uuid = UUID(opportunity_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid opportunity ID",
        )

    # Check opportunity exists
    opp = await db.execute(
        select(Opportunity).where(Opportunity.id == opp_uuid)
    )
    if not opp.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )

    # Check if already saved — idempotent
    existing = await db.execute(
        select(SavedOpportunity).where(
            SavedOpportunity.user_id == user.id,
            SavedOpportunity.opportunity_id == opp_uuid,
        )
    )
    existing_saved = existing.scalar_one_or_none()
    if existing_saved:
        response.status_code = status.HTTP_200_OK
        return existing_saved

    saved = SavedOpportunity(
        user_id=user.id,
        opportunity_id=opp_uuid,
    )
    db.add(saved)
    await db.flush()
    await db.refresh(saved)

    response.status_code = status.HTTP_201_CREATED
    return saved


@router.delete("/{opportunity_id}")
async def unsave_opportunity(
    opportunity_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a saved opportunity. Idempotent — removing twice is safe."""
    try:
        opp_uuid = UUID(opportunity_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid opportunity ID",
        )

    result = await db.execute(
        select(SavedOpportunity).where(
            SavedOpportunity.user_id == user.id,
            SavedOpportunity.opportunity_id == opp_uuid,
        )
    )
    saved = result.scalar_one_or_none()

    if saved:
        await db.delete(saved)
        await db.flush()

    return {"message": "Removed"}


@router.get("", response_model=SavedOpportunitiesListResponse)
async def list_saved_opportunities(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    category: Optional[str] = Query(None, description="Filter by category slug"),
    sort: Optional[str] = Query("saved_desc", description="Sort: saved_desc, deadline, updated_desc"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List saved opportunities with filtering, sorting, and pagination."""
    query = (
        select(SavedOpportunity)
        .where(SavedOpportunity.user_id == user.id)
        .options(
            selectinload(SavedOpportunity.opportunity)
            .selectinload(Opportunity.category)
        )
    )

    # Filter by category
    if category:
        query = query.join(
            Opportunity, SavedOpportunity.opportunity_id == Opportunity.id
        ).join(
            OpportunityCategory, Opportunity.category_id == OpportunityCategory.id
        ).where(OpportunityCategory.slug == category)

    # Sorting
    if sort == "deadline":
        query = query.join(
            Opportunity, SavedOpportunity.opportunity_id == Opportunity.id
        ).order_by(
            Opportunity.application_closing_date.asc().nullslast()
        )
    elif sort == "updated_desc":
        query = query.join(
            Opportunity, SavedOpportunity.opportunity_id == Opportunity.id
        ).order_by(Opportunity.updated_at.desc())
    else:
        query = query.order_by(SavedOpportunity.created_at.desc())

    # Count total
    count_query = select(func.count(SavedOpportunity.id)).where(
        SavedOpportunity.user_id == user.id
    )
    if category:
        count_query = count_query.join(
            Opportunity, SavedOpportunity.opportunity_id == Opportunity.id
        ).join(
            OpportunityCategory, Opportunity.category_id == OpportunityCategory.id
        ).where(OpportunityCategory.slug == category)

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Paginate
    result = await db.execute(query.offset(offset).limit(limit))
    saved_list = result.scalars().all()

    # Enrich with deadline states
    enriched = await _enrich_saved(saved_list, db)

    page = (offset // limit) + 1 if limit else 1

    return SavedOpportunitiesListResponse(
        items=enriched,
        total=total,
        page=page,
        limit=limit,
    )


@router.get("/check/{opportunity_id}")
async def check_saved(
    opportunity_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Check if an opportunity is saved by the current user."""
    try:
        opp_uuid = UUID(opportunity_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid opportunity ID",
        )

    result = await db.execute(
        select(SavedOpportunity).where(
            SavedOpportunity.user_id == user.id,
            SavedOpportunity.opportunity_id == opp_uuid,
        )
    )
    saved = result.scalar_one_or_none()

    return {"saved": saved is not None}


@router.get("/count")
async def saved_count(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get count of saved opportunities."""
    result = await db.execute(
        select(func.count(SavedOpportunity.id))
        .where(SavedOpportunity.user_id == user.id)
    )
    count = result.scalar()

    return {"count": count}
