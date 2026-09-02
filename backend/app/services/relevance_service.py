"""
Relevance Service — Ranking opportunities separate from eligibility.

Ranking answers: "Which matching opportunities should appear first?"
Eligibility answers: "Does this opportunity potentially match?"

Ranking MUST NOT override eligibility.
An opportunity that fails a hard eligibility requirement should not
become a top result because of relevance.
"""

from datetime import date, datetime
from typing import Dict, List, Optional, Any


# ── Ranking Signal Weights ──
# These are intentionally transparent and adjustable.
# Each signal contributes a score between 0.0 and 1.0.

WEIGHT_CATEGORY_INTEREST = 3.0    # User selected this category
WEIGHT_STATE_MATCH = 2.5          # User's state is available
WEIGHT_EDUCATION_MATCH = 2.0      # Education level matches
WEIGHT_AGE_MATCH = 1.5            # Age falls in range
WEIGHT_BUSINESS_INDUSTRY = 2.0    # Business industry matches
WEIGHT_BUSINESS_STAGE = 1.5       # Business stage matches
WEIGHT_DEADLINE_PROXIMITY = 1.0   # Closing soon = slightly higher priority
WEIGHT_FRESHNESS = 0.5            # Recently added/updated
WEIGHT_TAG_MATCH = 1.0            # Tags match interests

TOTAL_WEIGHT = (
    WEIGHT_CATEGORY_INTEREST + WEIGHT_STATE_MATCH + WEIGHT_EDUCATION_MATCH +
    WEIGHT_AGE_MATCH + WEIGHT_BUSINESS_INDUSTRY + WEIGHT_BUSINESS_STAGE +
    WEIGHT_DEADLINE_PROXIMITY + WEIGHT_FRESHNESS + WEIGHT_TAG_MATCH
)


def calculate_relevance(
    profile: Dict,
    opportunity: Dict,
    eligibility_status: str,
) -> Dict:
    """
    Calculate relevance score and reasons for an opportunity.
    
    This is SEPARATE from eligibility. An opportunity can be highly
    relevant but not eligible (e.g., right category, wrong age).
    
    Args:
        profile: User profile dictionary
        opportunity: Opportunity dictionary with extracted fields
        eligibility_status: Result from eligibility engine
        
    Returns:
        dict with:
            - score: Float 0-1 (for internal ranking only)
            - reasons: List of human-readable relevance reasons
            - signals: Dict of individual signal scores
    """
    signals = {}
    reasons = []
    
    # ── Category Interest Match ──
    user_interests = profile.get("interests", [])
    opp_category = opportunity.get("category_slug", "")
    
    if opp_category in user_interests:
        signals["category_interest"] = 1.0
        reasons.append({
            "type": "category_interest",
            "text": f"Matches your interest in {_category_label(opp_category)}",
            "positive": True,
        })
    else:
        signals["category_interest"] = 0.0
    
    # ── State Match ──
    user_state = profile.get("state")
    state_availability = opportunity.get("state_availability")
    
    if state_availability is None:
        # Available in all states
        signals["state_match"] = 1.0
        if user_state:
            reasons.append({
                "type": "state_match",
                "text": f"Available in {user_state}",
                "positive": True,
            })
    elif user_state and user_state in (state_availability or []):
        signals["state_match"] = 1.0
        reasons.append({
            "type": "state_match",
            "text": f"Available in {user_state}",
            "positive": True,
        })
    elif user_state:
        signals["state_match"] = 0.0
        reasons.append({
            "type": "state_mismatch",
            "text": f"May not be available in {user_state}",
            "positive": False,
        })
    else:
        signals["state_match"] = 0.5  # Unknown, don't penalize heavily
    
    # ── Education Match ──
    user_education = profile.get("education_level")
    opp_education_levels = opportunity.get("education_levels", [])
    
    if opp_education_levels and user_education:
        if user_education in opp_education_levels:
            signals["education_match"] = 1.0
            reasons.append({
                "type": "education_match",
                "text": f"Matches your education level",
                "positive": True,
            })
        else:
            signals["education_match"] = 0.0
    elif user_education:
        signals["education_match"] = 0.5  # No requirement specified
    else:
        signals["education_match"] = 0.0
    
    # ── Age Match ──
    user_age = _calculate_age(profile.get("date_of_birth"))
    min_age = opportunity.get("min_age")
    max_age = opportunity.get("max_age")
    
    if user_age is not None and (min_age is not None or max_age is not None):
        age_ok = True
        if min_age is not None and user_age < min_age:
            age_ok = False
        if max_age is not None and user_age > max_age:
            age_ok = False
        
        signals["age_match"] = 1.0 if age_ok else 0.0
        if age_ok:
            reasons.append({
                "type": "age_match",
                "text": f"Your age ({user_age}) falls within the required range",
                "positive": True,
            })
    else:
        signals["age_match"] = 0.5
    
    # ── Business Industry Match ──
    user_industries = profile.get("business_industries", [])
    opp_industries = opportunity.get("business_industries", [])
    
    if opp_industries and user_industries:
        overlap = set(user_industries) & set(opp_industries)
        if overlap:
            signals["business_industry"] = 1.0
            reasons.append({
                "type": "business_industry_match",
                "text": f"Matches your industry interest",
                "positive": True,
            })
        else:
            signals["business_industry"] = 0.0
    else:
        signals["business_industry"] = 0.5
    
    # ── Business Stage Match ──
    user_stage = profile.get("business_stage")
    opp_stages = opportunity.get("business_stages", [])
    
    if opp_stages and user_stage:
        if user_stage in opp_stages:
            signals["business_stage"] = 1.0
            reasons.append({
                "type": "business_stage_match",
                "text": f"Suitable for your business stage",
                "positive": True,
            })
        else:
            signals["business_stage"] = 0.0
    else:
        signals["business_stage"] = 0.5
    
    # ── Deadline Proximity ──
    closing_date = opportunity.get("application_closing_date")
    if closing_date:
        if isinstance(closing_date, str):
            closing_date = date.fromisoformat(closing_date)
        days_remaining = (closing_date - date.today()).days
        if 0 < days_remaining <= 14:
            signals["deadline_proximity"] = 1.0
        elif 0 < days_remaining <= 30:
            signals["deadline_proximity"] = 0.7
        else:
            signals["deadline_proximity"] = 0.3
    else:
        signals["deadline_proximity"] = 0.5
    
    # ── Freshness ──
    signals["freshness"] = 0.7  # Default moderate score
    
    # ── Tag Match ──
    user_tags = set()
    for interest in user_interests:
        user_tags.add(interest)
    opp_tags = set(opportunity.get("tags", []))
    
    if opp_tags and user_tags:
        overlap = user_tags & opp_tags
        if overlap:
            signals["tag_match"] = 1.0
        else:
            signals["tag_match"] = 0.0
    else:
        signals["tag_match"] = 0.3
    
    # ── Calculate weighted score ──
    weighted_sum = (
        signals.get("category_interest", 0) * WEIGHT_CATEGORY_INTEREST +
        signals.get("state_match", 0) * WEIGHT_STATE_MATCH +
        signals.get("education_match", 0) * WEIGHT_EDUCATION_MATCH +
        signals.get("age_match", 0) * WEIGHT_AGE_MATCH +
        signals.get("business_industry", 0) * WEIGHT_BUSINESS_INDUSTRY +
        signals.get("business_stage", 0) * WEIGHT_BUSINESS_STAGE +
        signals.get("deadline_proximity", 0) * WEIGHT_DEADLINE_PROXIMITY +
        signals.get("freshness", 0) * WEIGHT_FRESHNESS +
        signals.get("tag_match", 0) * WEIGHT_TAG_MATCH
    )
    
    score = weighted_sum / TOTAL_WEIGHT if TOTAL_WEIGHT > 0 else 0.0
    
    # ── CRITICAL: Ranking does NOT override eligibility ──
    # If not_matched, score is irrelevant (result won't be shown)
    # If insufficient_information, lower the score slightly to push
    # these results below clear matches
    if eligibility_status == "not_matched":
        score = 0.0
    elif eligibility_status == "insufficient_information":
        score = score * 0.8
    elif eligibility_status == "potential_match":
        score = score * 0.9
    
    return {
        "score": round(score, 4),
        "reasons": reasons,
        "signals": signals,
    }


def rank_results(results: List[Dict]) -> List[Dict]:
    """
    Sort results by relevance score within each eligibility group.
    
    Grouping order:
    1. likely_match (highest relevance first)
    2. potential_match (highest relevance first)
    3. insufficient_information (highest relevance first)
    
    not_matched results are excluded by default.
    
    Args:
        results: List of result dicts with eligibility and relevance
        
    Returns:
        Sorted list of results
    """
    status_order = {
        "likely_match": 0,
        "potential_match": 1,
        "insufficient_information": 2,
        "not_matched": 3,
    }
    
    def _get_sort_key(r):
        eligibility = r.get("eligibility")
        if hasattr(eligibility, "status"):
            elig_status = eligibility.status
        elif isinstance(eligibility, dict):
            elig_status = eligibility.get("status", "")
        else:
            elig_status = ""
        
        relevance = r.get("relevance")
        if hasattr(relevance, "score"):
            rel_score = relevance.score
        elif isinstance(relevance, dict):
            rel_score = relevance.get("score", 0)
        else:
            rel_score = 0
        
        return (
            status_order.get(elig_status, 4),
            -rel_score,
        )
    
    return sorted(
        results,
        key=_get_sort_key,
    )


def _calculate_age(date_of_birth: Optional[str]) -> Optional[int]:
    """Calculate age from date of birth string."""
    if not date_of_birth:
        return None
    try:
        if isinstance(date_of_birth, str):
            dob = date.fromisoformat(date_of_birth)
        else:
            dob = date_of_birth
        today = date.today()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    except (ValueError, TypeError):
        return None


def _category_label(slug: str) -> str:
    """Return human-readable category label."""
    return {
        "exams": "Competitive Exams",
        "schemes": "Government Schemes",
        "business": "Business Opportunities",
    }.get(slug, slug)
