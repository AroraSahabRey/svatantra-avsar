"""
Matching endpoint.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas import ProfileRequest, MatchResponse
from app.services.matching_service import MatchingService

router = APIRouter()


@router.post("", response_model=MatchResponse)
async def match_opportunities(
    profile: ProfileRequest,
    categories: Optional[List[str]] = Query(None, description="Filter by category slugs"),
    db: AsyncSession = Depends(get_db),
):
    """
    Match a profile against opportunities.
    
    Accepts a profile and returns personalized results with:
    - Eligibility evaluation (deterministic, separate from ranking)
    - Relevance ranking (within eligibility groups)
    - Deadline classification
    - Profile completeness
    - Follow-up suggestions for missing information
    
    Results are grouped by eligibility status:
    1. Likely matches (all known requirements pass)
    2. Potential matches (some requirements unknown)
    3. Needs more information (critical info missing)
    
    Not-matched results are hidden by default.
    """
    service = MatchingService(db)
    result = await service.match_profile(profile, category_slugs=categories)
    return result
