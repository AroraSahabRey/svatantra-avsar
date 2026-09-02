"""
Data quality checks and reporting service.
"""

from datetime import datetime, timedelta
from typing import Dict, List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Opportunity, OpportunityCategory, OfficialSource, EligibilityRule


async def get_data_quality_report(db: AsyncSession) -> Dict:
    """
    Generate a data quality report.
    Returns counts and quality metrics.
    """
    report = {}

    # Total opportunities
    result = await db.execute(select(func.count(Opportunity.id)))
    report["total_opportunities"] = result.scalar()

    # By pipeline status
    for status in ["discovered", "extracted", "needs_review", "verified", "published", "expired", "rejected"]:
        result = await db.execute(
            select(func.count(Opportunity.id)).where(Opportunity.pipeline_status == status)
        )
        report[f"pipeline_{status}"] = result.scalar()

    # By verification status
    for status in ["unverified", "pending", "verified", "outdated"]:
        result = await db.execute(
            select(func.count(Opportunity.id)).where(Opportunity.verification_status == status)
        )
        report[f"verification_{status}"] = result.scalar()

    # Demo vs real
    result = await db.execute(
        select(func.count(Opportunity.id)).where(Opportunity.is_demo == True)
    )
    report["demo_opportunities"] = result.scalar()
    report["real_opportunities"] = report["total_opportunities"] - report["demo_opportunities"]

    # By category
    result = await db.execute(
        select(OpportunityCategory.slug, func.count(Opportunity.id))
        .join(Opportunity)
        .group_by(OpportunityCategory.slug)
    )
    report["by_category"] = {row[0]: row[1] for row in result.all()}

    # Missing fields (real opportunities only)
    base_query = select(func.count(Opportunity.id)).where(Opportunity.is_demo == False)

    # Missing description
    result = await db.execute(
        base_query.where(Opportunity.description.is_(None))
    )
    report["missing_description"] = result.scalar()

    # Missing source organization
    result = await db.execute(
        base_query.where(Opportunity.source_organization.is_(None))
    )
    report["missing_organization"] = result.scalar()

    # Missing official URL
    result = await db.execute(
        base_query.where(Opportunity.official_website_url.is_(None))
    )
    report["missing_official_url"] = result.scalar()

    # Missing application URL
    result = await db.execute(
        base_query.where(Opportunity.application_url.is_(None))
    )
    report["missing_application_url"] = result.scalar()

    # Missing eligibility rules
    result = await db.execute(
        select(func.count(Opportunity.id))
        .where(Opportunity.is_demo == False)
        .where(~Opportunity.eligibility_rules.any())
    )
    report["missing_eligibility_rules"] = result.scalar()

    # Missing official sources
    result = await db.execute(
        select(func.count(Opportunity.id))
        .where(Opportunity.is_demo == False)
        .where(~Opportunity.official_sources.any())
    )
    report["missing_official_sources"] = result.scalar()

    # Needs review
    result = await db.execute(
        select(func.count(Opportunity.id)).where(
            Opportunity.pipeline_status == "needs_review"
        )
    )
    report["needs_review"] = result.scalar()

    # Expired (application closing date passed)
    result = await db.execute(
        select(func.count(Opportunity.id)).where(
            Opportunity.application_closing_date < datetime.utcnow().date(),
            Opportunity.is_demo == False,
            Opportunity.pipeline_status != "expired"
        )
    )
    report["potentially_expired"] = result.scalar()

    # Recently updated (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    result = await db.execute(
        select(func.count(Opportunity.id)).where(
            Opportunity.updated_at >= seven_days_ago
        )
    )
    report["recently_updated"] = result.scalar()

    return report


async def flag_expired_opportunities(db: AsyncSession) -> int:
    """
    Flag opportunities that may need review due to expiration.
    Returns count of flagged opportunities.
    """
    today = datetime.utcnow().date()

    # Find published opportunities with passed deadlines
    result = await db.execute(
        select(Opportunity).where(
            Opportunity.pipeline_status == "published",
            Opportunity.application_closing_date < today,
            Opportunity.is_demo == False,
        )
    )
    expired = result.scalars().all()

    count = 0
    for opp in expired:
        opp.pipeline_status = "needs_review"
        opp.review_after = datetime.utcnow()
        count += 1

    await db.commit()
    return count
