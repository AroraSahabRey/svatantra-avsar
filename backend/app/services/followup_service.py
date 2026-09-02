"""
Smart Follow-Up Service — Identify missing high-value profile fields.

Instead of asking every question during onboarding, the matching system
identifies missing information that would unlock more opportunities.
"""

from typing import Dict, List, Optional
from collections import Counter


# ── Field value labels for user-facing display ──

FIELD_LABELS = {
    "date_of_birth": "Date of birth",
    "state": "State",
    "education_level": "Education level",
    "category": "Category (SC/ST/OBC etc.)",
    "employment_status": "Employment status",
    "has_business": "Business status",
    "business_stage": "Business stage",
    "business_industries": "Industry interests",
    "business_capital": "Investment capacity",
}


def identify_follow_ups(
    profile: Dict,
    insufficient_results: List[Dict],
    potential_results: List[Dict],
    max_suggestions: int = 3,
) -> Dict:
    """
    Identify high-value missing fields based on matching results.
    
    Analyzes opportunities where the user is close to eligibility
    (potential_match or insufficient_information) and identifies
    which missing fields would unlock the most opportunities.
    
    Args:
        profile: User profile dictionary
        insufficient_results: Results with insufficient_information status
        potential_results: Results with potential_match status
        max_suggestions: Maximum number of follow-up suggestions
        
    Returns:
        dict with:
            - suggestions: List of field suggestions with impact info
            - message: Human-readable summary message
            - unlock_count: Number of additional opportunities affected
    """
    # Count how many opportunities need each missing field
    field_impact = Counter()
    field_opportunities = {}
    
    for result in insufficient_results + potential_results:
        unknown_reqs = result.get("unknown_requirements", [])
        for req in unknown_reqs:
            field = req.get("field", "")
            if field and field not in profile or profile.get(field) is None:
                field_impact[field] += 1
                if field not in field_opportunities:
                    field_opportunities[field] = []
                opp_name = result.get("opportunity", {}).get("name", "Unknown")
                field_opportunities[field].append(opp_name)
    
    # Sort by impact (fields that unlock the most opportunities first)
    sorted_fields = field_impact.most_common(max_suggestions)
    
    suggestions = []
    for field, count in sorted_fields:
        label = FIELD_LABELS.get(field, field.replace("_", " ").title())
        opps = field_opportunities.get(field, [])
        opp_count = len(opps)
        
        suggestions.append({
            "field": field,
            "label": label,
            "impact": count,
            "opportunity_count": opp_count,
            "example_opportunities": opps[:3],
            "message": f"Adding {label.lower()} could help check {opp_count} more opportunit{'y' if opp_count == 1 else 'ies'}.",
        })
    
    # Generate summary message
    total_unlocked = sum(s["opportunity_count"] for s in suggestions)
    
    if not suggestions:
        message = "Your profile has enough information for the current set of opportunities."
    elif len(suggestions) == 1:
        message = f"Add {suggestions[0]['label'].lower()} to check {total_unlocked} more opportunit{'y' if total_unlocked == 1 else 'ies'}."
    else:
        top_field = suggestions[0]["label"]
        message = f"Add {top_field.lower()} and other details to discover more opportunities."
    
    return {
        "suggestions": suggestions,
        "message": message,
        "unlock_count": total_unlocked,
    }


def get_smart_prompt(profile: Dict, all_unknown_fields: List[Dict]) -> Optional[Dict]:
    """
    Generate a smart prompt for the single most valuable missing field.
    
    Used for inline prompts like "Add household income to check more opportunities."
    
    Args:
        profile: User profile dictionary
        all_unknown_fields: All unknown fields from matching results
        
    Returns:
        Dict with field info and prompt, or None if no good prompt
    """
    if not all_unknown_fields:
        return None
    
    # Find the most common unknown field
    field_counts = Counter(f.get("field", "") for f in all_unknown_fields)
    if not field_counts:
        return None
    
    top_field, count = field_counts.most_common(1)[0]
    if not top_field:
        return None
    
    label = FIELD_LABELS.get(top_field, top_field.replace("_", " ").title())
    
    return {
        "field": top_field,
        "label": label,
        "count": count,
        "prompt": f"Add {label.lower()} to check {count} more opportunit{'y' if count == 1 else 'ies'}.",
        "action_text": f"Add {label}",
    }
