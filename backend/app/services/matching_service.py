"""
Matching Service — Enhanced matching with real opportunity support.

Pipeline:
1. Retrieve candidate opportunities (DB-level filtering)
2. Filter by category where appropriate
3. Evaluate eligibility (deterministic engine)
4. Calculate relevance (separate from eligibility)
5. Classify deadlines
6. Rank results within eligibility groups
7. Generate follow-up suggestions
8. Return structured results
"""

from datetime import date
from typing import Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.models import Opportunity, OpportunityCategory
from app.schemas import (
    ProfileRequest,
    MatchResult,
    EligibilityResult,
    RelevanceResult,
    DeadlineInfo,
    MatchCounts,
    MatchResponse,
    ProfileCompleteness,
    OpportunityResponse,
)
from app.services.eligibility_engine import evaluate_eligibility
from app.services.relevance_service import calculate_relevance, rank_results
from app.services.deadline_service import classify_deadline
from app.services.profile_completeness import calculate_profile_completeness
from app.services.followup_service import identify_follow_ups


# ── Result limit for MVP ──
MAX_RESULTS = 100


class MatchingService:
    """Service for matching profiles to opportunities."""

    def __init__(self, db: AsyncSession):
        self.db = db

    def _profile_to_dict(self, profile: ProfileRequest) -> Dict:
        """Convert a ProfileRequest to a dictionary for the eligibility engine."""
        return {
            "interests": profile.interests,
            "date_of_birth": profile.date_of_birth.isoformat() if profile.date_of_birth else None,
            "state": profile.state,
            "district": profile.district,
            "education_level": profile.education_level,
            "education_stream": profile.education_stream,
            "category": profile.category,
            "employment_status": profile.employment_status,
            "has_business": profile.has_business,
            "business_stage": profile.business_stage,
            "business_industries": profile.business_industries,
            "business_capital": profile.business_capital,
        }

    def _opportunity_to_response(self, opportunity: Opportunity) -> OpportunityResponse:
        """Convert an Opportunity model to OpportunityResponse schema."""
        return OpportunityResponse(
            id=opportunity.id,
            name=opportunity.name,
            slug=opportunity.slug,
            description=opportunity.description,
            full_description=opportunity.full_description,
            type=opportunity.type,
            scope=opportunity.scope,
            state_availability=opportunity.state_availability,
            target_beneficiaries=opportunity.target_beneficiaries,
            benefits=opportunity.benefits,
            required_documents=opportunity.required_documents,
            application_process=opportunity.application_process,
            application_url=opportunity.application_url,
            application_opening_date=opportunity.application_opening_date,
            application_closing_date=opportunity.application_closing_date,
            exam_date=opportunity.exam_date,
            status=opportunity.status,
            is_featured=opportunity.is_featured,
            source_organization=opportunity.source_organization,
            official_website_url=opportunity.official_website_url,
            official_notification_url=opportunity.official_notification_url,
            tags=opportunity.tags,
            is_demo=opportunity.is_demo,
            category={
                "id": opportunity.category.id,
                "name": opportunity.category.name,
                "slug": opportunity.category.slug,
                "description": opportunity.category.description,
                "icon": opportunity.category.icon,
                "color": opportunity.category.color,
                "sort_order": opportunity.category.sort_order,
                "is_active": opportunity.category.is_active,
            },
            official_sources=[
                {
                    "id": s.id,
                    "label": s.label,
                    "url": s.url,
                    "type": s.type,
                    "is_primary": s.is_primary,
                }
                for s in opportunity.official_sources
            ] if opportunity.official_sources else [],
            important_dates=[],
            benefits_list=[],
            documents=[],
            verification_status=opportunity.verification_status or "unverified",
            last_verified_date=opportunity.last_verified_date,
            created_at=opportunity.created_at,
            updated_at=opportunity.updated_at,
        )

    def _extract_opportunity_fields(self, opportunity: Opportunity) -> Dict:
        """Extract fields from opportunity for relevance calculation."""
        # Try to extract age/education from eligibility rules
        min_age = None
        max_age = None
        education_levels = []
        
        if opportunity.eligibility_rules:
            for rule in opportunity.eligibility_rules:
                if not rule.is_active:
                    continue
                for cond in rule.conditions:
                    if cond.field == "age" and cond.operator == "gte":
                        min_age = cond.value
                    elif cond.field == "age" and cond.operator == "lte":
                        max_age = cond.value
                    elif cond.field == "education_level" and cond.operator == "in":
                        if isinstance(cond.value, list):
                            education_levels = cond.value
        
        return {
            "category_slug": opportunity.category.slug if opportunity.category else "",
            "state_availability": opportunity.state_availability,
            "min_age": min_age,
            "max_age": max_age,
            "education_levels": education_levels,
            "tags": opportunity.tags or [],
            "application_closing_date": opportunity.application_closing_date,
        }

    async def _get_candidates(
        self,
        category_slugs: Optional[List[str]] = None,
        include_demo: bool = True,
    ) -> List[Opportunity]:
        """
        Retrieve candidate opportunities with DB-level filtering.
        Only returns public, non-rejected opportunities.
        """
        stmt = select(Opportunity).options(
            selectinload(Opportunity.category),
            selectinload(Opportunity.official_sources),
            selectinload(Opportunity.eligibility_rules),
        )
        
        # Filter by pipeline status — only published or demo
        if include_demo:
            stmt = stmt.where(
                (Opportunity.pipeline_status == "published") |
                (Opportunity.is_demo == True)
            )
        else:
            stmt = stmt.where(
                (Opportunity.pipeline_status == "published") &
                (Opportunity.is_demo == False)
            )
        
        # Exclude rejected
        stmt = stmt.where(Opportunity.pipeline_status != "rejected")
        
        # Filter by category
        if category_slugs:
            stmt = stmt.join(OpportunityCategory)
            stmt = stmt.where(OpportunityCategory.slug.in_(category_slugs))
        
        # Limit results for MVP
        stmt = stmt.limit(MAX_RESULTS)
        
        result = await self.db.execute(stmt)
        opportunities = result.scalars().unique().all()
        
        return opportunities

    async def _load_rules(self, opportunity: Opportunity) -> List[Dict]:
        """Load eligibility rules for an opportunity."""
        from app.models import EligibilityRule, EligibilityCondition
        
        stmt = select(EligibilityRule).options(
            selectinload(EligibilityRule.conditions)
        ).where(
            EligibilityRule.opportunity_id == opportunity.id,
            EligibilityRule.is_active == True,
        )
        
        result = await self.db.execute(stmt)
        rules = result.scalars().all()
        
        return [
            {
                "id": str(rule.id),
                "description": rule.description,
                "logic": rule.logic,
                "conditions": [
                    {
                        "field": c.field,
                        "operator": c.operator,
                        "value": c.value,
                        "value_type": c.value_type,
                    }
                    for c in rule.conditions
                ],
            }
            for rule in rules
        ]

    async def match_profile(
        self,
        profile: ProfileRequest,
        category_slugs: Optional[List[str]] = None,
    ) -> MatchResponse:
        """
        Match a profile against opportunities.
        
        Pipeline:
        1. Retrieve candidates (DB-level filtering)
        2. For each candidate: evaluate eligibility
        3. Calculate relevance (separate from eligibility)
        4. Classify deadlines
        5. Rank within eligibility groups
        6. Generate follow-up suggestions
        7. Calculate profile completeness
        """
        profile_dict = self._profile_to_dict(profile)
        
        # 1. Retrieve candidates (filter by interests if provided)
        category_slugs_from_interests = None
        if profile.interests:
            # Map user interests to category slugs
            interest_map = {
                "exams": ["exams"],
                "schemes": ["schemes"],
                "business": ["business"],
            }
            mapped = []
            for interest in profile.interests:
                mapped.extend(interest_map.get(interest, []))
            if mapped:
                category_slugs_from_interests = mapped
            # Merge with explicit category_slugs if provided
            if category_slugs:
                category_slugs_from_interests = list(set((category_slugs_from_interests or []) + category_slugs))
        
        opportunities = await self._get_candidates(
            category_slugs=category_slugs_from_interests,
            include_demo=False,
        )
        
        results = []
        all_unknown_fields = []
        
        for opportunity in opportunities:
            # 2. Load and evaluate eligibility
            rules = await self._load_rules(opportunity)
            eligibility_result = evaluate_eligibility(profile_dict, rules)
            
            # 3. Calculate relevance (separate from eligibility)
            opp_fields = self._extract_opportunity_fields(opportunity)
            relevance_result = calculate_relevance(
                profile_dict, opp_fields, eligibility_result.status
            )
            
            # 4. Classify deadline
            deadline_info = classify_deadline(
                opening_date=opportunity.application_opening_date,
                closing_date=opportunity.application_closing_date,
                exam_date=opportunity.exam_date,
            )
            
            # Collect unknown fields for follow-ups
            all_unknown_fields.extend(eligibility_result.unknown_requirements)
            
            # Build result
            results.append({
                "opportunity": self._opportunity_to_response(opportunity),
                "eligibility": EligibilityResult(
                    status=eligibility_result.status,
                    matched=eligibility_result.matched,
                    confidence=eligibility_result.confidence,
                    reasons=eligibility_result.reasons,
                    failed_requirements=eligibility_result.failed_requirements,
                    unknown_requirements=eligibility_result.unknown_requirements,
                    explanation=eligibility_result.explanation,
                ),
                "relevance": RelevanceResult(
                    score=relevance_result["score"],
                    reasons=relevance_result["reasons"],
                    signals=relevance_result["signals"],
                ),
                "deadline": DeadlineInfo(
                    status=deadline_info["status"],
                    label=deadline_info["label"],
                    detail=deadline_info["detail"],
                    days_remaining=deadline_info["days_remaining"],
                    is_tentative=deadline_info["is_tentative"],
                ),
                "eligibility_status": eligibility_result.status,  # For sorting
            })
        
        # 5. Rank results within eligibility groups
        ranked_results = rank_results(results)
        
        # Remove internal sorting key
        for r in ranked_results:
            r.pop("eligibility_status", None)
        
        # 6. Count results by status
        counts = MatchCounts(
            likely_match=sum(1 for r in ranked_results if r["eligibility"].status == "likely_match"),
            potential_match=sum(1 for r in ranked_results if r["eligibility"].status == "potential_match"),
            insufficient_information=sum(1 for r in ranked_results if r["eligibility"].status == "insufficient_information"),
            not_matched=sum(1 for r in ranked_results if r["eligibility"].status == "not_matched"),
            total=len(ranked_results),
        )
        
        # 7. Filter out not_matched results (hide non-eligible opportunities)
        visible_results = [r for r in ranked_results if r["eligibility"].status != "not_matched"]
        
        # 8. Profile completeness
        completeness = calculate_profile_completeness(profile_dict)
        
        # 9. Follow-up suggestions
        insufficient_results = [
            r for r in ranked_results if r["eligibility"].status == "insufficient_information"
        ]
        potential_results = [
            r for r in ranked_results if r["eligibility"].status == "potential_match"
        ]
        follow_ups = identify_follow_ups(profile_dict, insufficient_results, potential_results)
        
        # 10. Profile summary (avoid exposing sensitive data)
        profile_summary = {
            "interests": profile.interests,
            "state": profile.state,
            "education_level": profile.education_level,
            "category": profile.category,
        }
        
        return MatchResponse(
            profile_summary=profile_summary,
            results=[MatchResult(**r) for r in visible_results],
            counts=counts,
            profile_completeness=ProfileCompleteness(**completeness),
            follow_ups=follow_ups,
            meta={
                "total": len(visible_results),
                "matched": counts.likely_match + counts.potential_match,
                "total_evaluated": len(opportunities),
                "total_visible": len(visible_results),
                "hidden_not_matched": counts.not_matched,
            },
        )
