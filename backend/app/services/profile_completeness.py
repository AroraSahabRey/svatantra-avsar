"""
Profile Completeness Service — Field coverage based on selected interests.

Only counts fields that are useful for the user's selected interest categories.
A user interested only in exams should not need business information to reach 100%.
"""

from typing import Dict, List, Optional


# ── Field definitions by category ──
# Each field has: field_name, display_name, weight
# Weight determines how important this field is for the category.

CORE_FIELDS = [
    {"field": "interests", "display": "Interests", "weight": 2.0},
]

EXAM_FIELDS = [
    {"field": "date_of_birth", "display": "Date of birth", "weight": 3.0},
    {"field": "state", "display": "State", "weight": 2.0},
    {"field": "education_level", "display": "Education level", "weight": 3.0},
    {"field": "category", "display": "Category (SC/ST/OBC etc.)", "weight": 2.0},
]

SCHEME_FIELDS = [
    {"field": "state", "display": "State", "weight": 3.0},
    {"field": "category", "display": "Category (SC/ST/OBC etc.)", "weight": 2.0},
    {"field": "education_level", "display": "Education level", "weight": 1.5},
    {"field": "employment_status", "display": "Employment status", "weight": 2.0},
]

BUSINESS_FIELDS = [
    {"field": "has_business", "display": "Business status", "weight": 2.0},
    {"field": "business_stage", "display": "Business stage", "weight": 2.0},
    {"field": "business_industries", "display": "Industry interests", "weight": 3.0},
    {"field": "business_capital", "display": "Investment capacity", "weight": 2.0},
    {"field": "state", "display": "State", "weight": 1.5},
]

# Map category slugs to their relevant fields
CATEGORY_FIELDS = {
    "exams": EXAM_FIELDS,
    "schemes": SCHEME_FIELDS,
    "business": BUSINESS_FIELDS,
}


def calculate_profile_completeness(
    profile: Dict,
    interests: Optional[List[str]] = None,
) -> Dict:
    """
    Calculate profile completeness based on selected interests.
    
    Only counts fields relevant to the user's selected categories.
    A user interested in exams only should not be penalized for
    missing business fields.
    
    Args:
        profile: User profile dictionary
        interests: Override interests list (if not in profile)
        
    Returns:
        dict with:
            - percentage: Float 0-100
            - filled_fields: List of field names that are filled
            - missing_fields: List of dicts with field info
            - category_breakdown: Dict of category completeness
    """
    user_interests = interests or profile.get("interests", [])
    
    if not user_interests:
        # No interests selected — use all fields
        all_fields = CORE_FIELDS + EXAM_FIELDS + SCHEME_FIELDS + BUSINESS_FIELDS
    else:
        # Build field list from selected interests
        all_fields = list(CORE_FIELDS)
        for interest in user_interests:
            if interest in CATEGORY_FIELDS:
                all_fields.extend(CATEGORY_FIELDS[interest])
    
    # Deduplicate fields (same field might appear in multiple categories)
    seen_fields = set()
    unique_fields = []
    for f in all_fields:
        if f["field"] not in seen_fields:
            seen_fields.add(f["field"])
            unique_fields.append(f)
    
    # Calculate completeness
    total_weight = 0
    filled_weight = 0
    filled_fields = []
    missing_fields = []
    
    for field_info in unique_fields:
        field_name = field_info["field"]
        weight = field_info["weight"]
        display = field_info["display"]
        
        value = profile.get(field_name)
        is_filled = _is_field_filled(field_name, value)
        
        total_weight += weight
        if is_filled:
            filled_weight += weight
            filled_fields.append(field_name)
        else:
            missing_fields.append({
                "field": field_name,
                "display": display,
                "weight": weight,
            })
    
    percentage = (filled_weight / total_weight * 100) if total_weight > 0 else 0
    
    # Category breakdown
    category_breakdown = {}
    if user_interests:
        for interest in user_interests:
            if interest in CATEGORY_FIELDS:
                cat_fields = CATEGORY_FIELDS[interest]
                cat_total = sum(f["weight"] for f in cat_fields)
                cat_filled = sum(
                    f["weight"] for f in cat_fields
                    if _is_field_filled(f["field"], profile.get(f["field"]))
                )
                cat_pct = (cat_filled / cat_total * 100) if cat_total > 0 else 0
                category_breakdown[interest] = round(cat_pct, 1)
    
    return {
        "percentage": round(percentage, 1),
        "filled_fields": filled_fields,
        "missing_fields": missing_fields,
        "category_breakdown": category_breakdown,
    }


def _is_field_filled(field_name: str, value) -> bool:
    """Check if a field has a meaningful value."""
    if value is None:
        return False
    if isinstance(value, str) and value.strip() == "":
        return False
    if isinstance(value, list) and len(value) == 0:
        return False
    if isinstance(value, bool):
        return True  # Even False is a valid answer
    return True


def get_missing_fields_summary(profile: Dict) -> str:
    """
    Get a human-readable summary of missing fields.
    Used for "Complete your profile" prompts.
    """
    completeness = calculate_profile_completeness(profile)
    missing = completeness["missing_fields"]
    
    if not missing:
        return "Your profile is complete!"
    
    field_names = [f["display"] for f in missing[:3]]
    remaining = len(missing) - 3
    
    summary = f"Add {', '.join(field_names)}"
    if remaining > 0:
        summary += f" and {remaining} more"
    summary += " to discover more opportunities."
    
    return summary
