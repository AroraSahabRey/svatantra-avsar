"""
Service for opportunity-related operations.
"""

from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Opportunity, OpportunityCategory


class OpportunityService:
    """Service for opportunity operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_categories(self) -> List[OpportunityCategory]:
        """Get all active categories."""
        result = await self.db.execute(
            select(OpportunityCategory)
            .where(OpportunityCategory.is_active == True)
            .order_by(OpportunityCategory.sort_order)
        )
        return result.scalars().all()

    async def get_category_by_slug(self, slug: str) -> Optional[OpportunityCategory]:
        """Get a category by slug."""
        result = await self.db.execute(
            select(OpportunityCategory).where(OpportunityCategory.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_opportunities(
        self,
        category_slug: Optional[str] = None,
        state: Optional[str] = None,
        search: Optional[str] = None,
        page: int = 1,
        per_page: int = 20,
        is_demo: Optional[bool] = None,
    ) -> Tuple[List[Opportunity], int]:
        """
        Get opportunities with filtering and pagination.
        
        Returns:
            Tuple of (list of opportunities, total count)
        """
        query = select(Opportunity).options(
            selectinload(Opportunity.category),
            selectinload(Opportunity.official_sources),
            selectinload(Opportunity.important_dates),
            selectinload(Opportunity.benefits_list),
            selectinload(Opportunity.documents),
        )
        
        # Filter by category
        if category_slug:
            query = query.join(OpportunityCategory)
            query = query.where(OpportunityCategory.slug == category_slug)
        
        # Filter by state
        if state:
            # JSONB query: state_availability contains the state or is null (all states)
            query = query.where(
                (Opportunity.state_availability.is_(None)) |
                (Opportunity.state_availability.contains([state]))
            )
        
        # Filter by demo status
        if is_demo is not None:
            query = query.where(Opportunity.is_demo == is_demo)
        
        # Search
        if search:
            search_term = f"%{search}%"
            query = query.where(
                (Opportunity.name.ilike(search_term)) |
                (Opportunity.description.ilike(search_term)) |
                (Opportunity.source_organization.ilike(search_term))
            )
        
        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        # Paginate
        offset = (page - 1) * per_page
        query = query.offset(offset).limit(per_page)
        
        result = await self.db.execute(query)
        opportunities = result.scalars().all()
        
        return opportunities, total

    async def get_opportunity_by_slug(self, slug: str) -> Optional[Opportunity]:
        """Get a single opportunity by slug with all related data."""
        result = await self.db.execute(
            select(Opportunity)
            .options(
                selectinload(Opportunity.category),
                selectinload(Opportunity.official_sources),
                selectinload(Opportunity.important_dates),
                selectinload(Opportunity.benefits_list),
                selectinload(Opportunity.documents),
                selectinload(Opportunity.eligibility_rules),
            )
            .where(Opportunity.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_opportunity_by_id(self, opportunity_id: UUID) -> Optional[Opportunity]:
        """Get a single opportunity by ID."""
        result = await self.db.execute(
            select(Opportunity)
            .options(
                selectinload(Opportunity.category),
                selectinload(Opportunity.official_sources),
                selectinload(Opportunity.eligibility_rules),
            )
            .where(Opportunity.id == opportunity_id)
        )
        return result.scalar_one_or_none()

    async def get_all_opportunities_for_matching(
        self,
        category_slugs: Optional[List[str]] = None,
        is_demo: bool = True,
    ) -> List[Opportunity]:
        """
        Get all opportunities for matching (with rules loaded).
        Used by the matching service.
        """
        query = select(Opportunity).options(
            selectinload(Opportunity.category),
            selectinload(Opportunity.eligibility_rules),
            selectinload(Opportunity.official_sources),
        )
        
        if is_demo is not None:
            query = query.where(Opportunity.is_demo == is_demo)
        
        if category_slugs:
            query = query.join(OpportunityCategory)
            query = query.where(OpportunityCategory.slug.in_(category_slugs))
        
        result = await self.db.execute(query)
        return result.scalars().all()
