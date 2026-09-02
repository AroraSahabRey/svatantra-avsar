"""
Opportunity endpoints.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas import (
    CategoryResponse,
    OpportunityResponse,
    OpportunityListResponse,
)
from app.services.opportunity_service import OpportunityService

router = APIRouter()
categories_router = APIRouter()


@categories_router.get("", response_model=list[CategoryResponse])
async def get_categories(db: AsyncSession = Depends(get_db)):
    """Get all active categories."""
    service = OpportunityService(db)
    categories = await service.get_categories()
    return categories


@router.get("", response_model=OpportunityListResponse)
async def get_opportunities(
    category: Optional[str] = Query(None, description="Filter by category slug"),
    state: Optional[str] = Query(None, description="Filter by state"),
    search: Optional[str] = Query(None, description="Search in name, description, organization"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
):
    """
    Get opportunities with filtering and pagination.
    
    Supports:
    - Category filtering
    - State filtering
    - Full-text search
    - Pagination
    """
    service = OpportunityService(db)
    opportunities, total = await service.get_opportunities(
        category_slug=category,
        state=state,
        search=search,
        page=page,
        per_page=per_page,
    )
    
    pages = (total + per_page - 1) // per_page
    
    return OpportunityListResponse(
        items=opportunities,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )


@router.get("/{slug}", response_model=OpportunityResponse)
async def get_opportunity(
    slug: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single opportunity by slug."""
    service = OpportunityService(db)
    opportunity = await service.get_opportunity_by_slug(slug)
    
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return opportunity
