"""
Search endpoint for opportunities.
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from app.core.database import get_db
from app.models import Opportunity, OpportunityCategory
from app.schemas import OpportunityListResponse
from app.services.search_service import search_opportunities, search_with_relevance

router = APIRouter()


@router.get("", response_model=OpportunityListResponse)
async def search(
    q: str = Query(..., min_length=1, description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category slug"),
    state: Optional[str] = Query(None, description="Filter by state"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    relevance: bool = Query(True, description="Use relevance ranking"),
    db: AsyncSession = Depends(get_db),
):
    """
    Search opportunities with full-text search.
    
    Supports:
    - Full-text search across name, description, organization
    - Category filtering
    - State filtering
    - Relevance ranking
    - Pagination
    """
    if relevance:
        opportunities, total = await search_with_relevance(
            db, q, category_slug=category, page=page, per_page=per_page
        )
    else:
        opportunities, total = await search_opportunities(
            db, q, category_slug=category, state=state, page=page, per_page=per_page
        )
    
    pages = (total + per_page - 1) // per_page
    
    return OpportunityListResponse(
        items=opportunities,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )
