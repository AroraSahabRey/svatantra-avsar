"""
Search service using PostgreSQL full-text search.
"""

from typing import List, Optional, Tuple
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Opportunity, OpportunityCategory


async def search_opportunities(
    db: AsyncSession,
    query: str,
    category_slug: Optional[str] = None,
    state: Optional[str] = None,
    is_demo: Optional[bool] = None,
    pipeline_status: Optional[str] = None,
    page: int = 1,
    per_page: int = 20,
) -> Tuple[List[Opportunity], int]:
    """
    Search opportunities using PostgreSQL full-text search.
    
    Args:
        db: Database session
        query: Search query string
        category_slug: Optional category filter
        state: Optional state filter
        is_demo: Optional demo filter
        pipeline_status: Optional pipeline status filter
        page: Page number
        per_page: Items per page
    
    Returns:
        Tuple of (list of opportunities, total count)
    """
    # Build base query
    stmt = select(Opportunity).options(
        selectinload(Opportunity.category),
        selectinload(Opportunity.official_sources),
        selectinload(Opportunity.important_dates),
        selectinload(Opportunity.benefits_list),
        selectinload(Opportunity.documents),
    )

    # Filter by demo status
    if is_demo is not None:
        stmt = stmt.where(Opportunity.is_demo == is_demo)

    # Filter by pipeline status
    if pipeline_status:
        stmt = stmt.where(Opportunity.pipeline_status == pipeline_status)
    else:
        # By default, only show published/demo opportunities
        stmt = stmt.where(
            (Opportunity.pipeline_status == "published") |
            (Opportunity.is_demo == True)
        )

    # Filter by category
    if category_slug:
        stmt = stmt.join(OpportunityCategory)
        stmt = stmt.where(OpportunityCategory.slug == category_slug)

    # Filter by state
    if state:
        stmt = stmt.where(
            (Opportunity.state_availability.is_(None)) |
            (Opportunity.state_availability.contains([state]))
        )

    # Full-text search
    if query:
        search_term = f"%{query}%"
        stmt = stmt.where(
            (Opportunity.name.ilike(search_term)) |
            (Opportunity.description.ilike(search_term)) |
            (Opportunity.source_organization.ilike(search_term))
        )

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # Paginate
    offset = (page - 1) * per_page
    stmt = stmt.offset(offset).limit(per_page)

    # Execute
    result = await db.execute(stmt)
    opportunities = result.scalars().all()

    return opportunities, total


async def search_with_relevance(
    db: AsyncSession,
    query: str,
    category_slug: Optional[str] = None,
    page: int = 1,
    per_page: int = 20,
) -> Tuple[List[dict], int]:
    """
    Search with basic relevance ranking.
    
    Priority:
    1. Exact title match
    2. Title contains query
    3. Description contains query
    4. Organization contains query
    """
    if not query:
        return await search_opportunities(db, "", category_slug=category_slug, page=page, per_page=per_page)

    # Build search with ranking
    search_lower = f"%{query.lower()}%"

    # Primary: title contains
    primary_stmt = select(Opportunity).options(
        selectinload(Opportunity.category),
        selectinload(Opportunity.official_sources),
        selectinload(Opportunity.important_dates),
        selectinload(Opportunity.benefits_list),
        selectinload(Opportunity.documents),
    ).where(
        func.lower(Opportunity.name).like(search_lower)
    )

    if category_slug:
        primary_stmt = primary_stmt.join(OpportunityCategory)
        primary_stmt = primary_stmt.where(OpportunityCategory.slug == category_slug)

    primary_stmt = primary_stmt.where(
        (Opportunity.pipeline_status == "published") |
        (Opportunity.is_demo == True)
    )

    result = await db.execute(primary_stmt)
    primary_results = list(result.scalars().all())

    # Secondary: description or org contains
    secondary_stmt = select(Opportunity).options(
        selectinload(Opportunity.category),
        selectinload(Opportunity.official_sources),
        selectinload(Opportunity.important_dates),
        selectinload(Opportunity.benefits_list),
        selectinload(Opportunity.documents),
    ).where(
        (func.lower(Opportunity.description).like(search_lower)) |
        (func.lower(Opportunity.source_organization).like(search_lower))
    )

    if category_slug:
        secondary_stmt = secondary_stmt.join(OpportunityCategory)
        secondary_stmt = secondary_stmt.where(OpportunityCategory.slug == category_slug)

    secondary_stmt = secondary_stmt.where(
        (Opportunity.pipeline_status == "published") |
        (Opportunity.is_demo == True)
    )

    # Exclude already found
    primary_ids = [o.id for o in primary_results]
    if primary_ids:
        secondary_stmt = secondary_stmt.where(Opportunity.id.notin_(primary_ids))

    result = await db.execute(secondary_stmt)
    secondary_results = list(result.scalars().all())

    # Combine with relevance order
    all_results = primary_results + secondary_results
    total = len(all_results)

    # Paginate
    start = (page - 1) * per_page
    end = start + per_page
    paginated = all_results[start:end]

    return paginated, total
