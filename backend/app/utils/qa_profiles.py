"""
QA Profile Suite — Realistic Indian user profiles for validation.

Each profile represents a typical user persona.
Used to validate that the matching system produces sensible results.
"""

from datetime import date, timedelta


def _dob(years_ago: int) -> str:
    """Generate a date of birth string for someone who is approximately `years_ago` years old."""
    today = date.today()
    return date(today.year - years_ago, today.month, today.day).isoformat()


# ═══════════════════════════════════════════════════════
# QA PROFILES
# ═══════════════════════════════════════════════════════

QA_PROFILES = {
    "profile_01_young_student": {
        "description": "21-year-old undergraduate student, Punjab, General, interested in exams",
        "profile": {
            "interests": ["exams"],
            "date_of_birth": _dob(21),
            "state": "Punjab",
            "education_level": "undergraduate",
            "category": "general",
            "employment_status": "student",
            "has_business": False,
        },
        "expected_behavior": {
            "should_match_exams": True,
            "should_not_match_business_only": True,
            "expected_exam_age_eligible": True,  # Age 21 >= 18
            "expected_exam_education_issue": True,  # undergraduate may not qualify for graduate-required exams
        },
    },

    "profile_02_bcom_graduate": {
        "description": "24-year-old B.Com graduate, Punjab, General, interested in exams + business",
        "profile": {
            "interests": ["exams", "business"],
            "date_of_birth": _dob(24),
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
            "employment_status": "student",
            "has_business": False,
        },
        "expected_behavior": {
            "should_match_exams": True,
            "should_match_business": True,
            "expected_exam_eligible": True,  # Age 24, graduate
        },
    },

    "profile_03_employed_graduate": {
        "description": "28-year-old employed graduate, Maharashtra, General, interested in schemes",
        "profile": {
            "interests": ["schemes"],
            "date_of_birth": _dob(28),
            "state": "Maharashtra",
            "education_level": "graduate",
            "category": "general",
            "employment_status": "employed",
            "has_business": False,
        },
        "expected_behavior": {
            "should_match_schemes": True,
            "should_not_return_exams_as_primary": True,
        },
    },

    "profile_04_business_owner": {
        "description": "35-year-old business owner, Punjab, interested in business + schemes, food industry",
        "profile": {
            "interests": ["business", "schemes"],
            "date_of_birth": _dob(35),
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
            "employment_status": "business_owner",
            "has_business": True,
            "business_stage": "operating",
            "business_industries": ["food", "food-processing"],
            "business_capital": "5l_10l",
        },
        "expected_behavior": {
            "should_match_business": True,
            "should_match_food_opportunities": True,
            "expected_exam_age_issue": True,  # Age 35 may exceed some exam limits
        },
    },

    "profile_05_aspiring_food_entrepreneur": {
        "description": "25-year-old planning to start food business, Punjab, limited capital",
        "profile": {
            "interests": ["business"],
            "date_of_birth": _dob(25),
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
            "employment_status": "self_employed",
            "has_business": False,
            "business_stage": "planning",
            "business_industries": ["food", "food-processing"],
            "business_capital": "1l_5l",
        },
        "expected_behavior": {
            "should_match_food_business": True,
            "should_match_loan_schemes": True,
        },
    },

    "profile_06_farmer": {
        "description": "Farmer/agriculture-related profile, Bihar",
        "profile": {
            "interests": ["schemes"],
            "date_of_birth": _dob(40),
            "state": "Bihar",
            "education_level": "10th",
            "category": "general",
            "employment_status": "self_employed",
            "has_business": True,
            "business_stage": "operating",
            "business_industries": ["agriculture"],
        },
        "expected_behavior": {
            "should_match_farming_schemes": True,
            "should_match_pmfby": True,
            "should_match_kcc": True,
        },
    },

    "profile_07_woman_entrepreneur": {
        "description": "Woman interested in starting a business, Karnataka, SC category",
        "profile": {
            "interests": ["business", "schemes"],
            "date_of_birth": _dob(27),
            "state": "Karnataka",
            "education_level": "graduate",
            "category": "sc",
            "employment_status": "looking_for_work",
            "has_business": False,
            "business_stage": "exploring",
            "business_industries": ["retail", "services"],
        },
        "expected_behavior": {
            "should_match_stand_up_india": True,  # SC category
            "should_match_business_schemes": True,
        },
    },

    "profile_08_missing_age": {
        "description": "Incomplete profile with missing age, Punjab, graduate",
        "profile": {
            "interests": ["exams"],
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
        },
        "expected_behavior": {
            "should_have_insufficient_info_for_age_rules": True,
            "education_still_evaluated": True,
        },
    },

    "profile_09_missing_state": {
        "description": "Incomplete profile with missing state, graduate",
        "profile": {
            "interests": ["exams", "schemes"],
            "date_of_birth": _dob(25),
            "education_level": "graduate",
            "category": "general",
        },
        "expected_behavior": {
            "should_have_insufficient_info_for_state_rules": True,
            "age_still_evaluated": True,
        },
    },

    "profile_10_over_age_limit": {
        "description": "Profile that should clearly fail age requirement (age 45, max 32)",
        "profile": {
            "interests": ["exams"],
            "date_of_birth": _dob(45),
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
        },
        "expected_behavior": {
            "should_fail_age_requirement": True,
            "expected_status": "not_matched",
        },
    },
}


# ═══════════════════════════════════════════════════════
# RULES DERIVED FROM REAL DATA
# These mirror the rules that would be generated by import_service.py
# from the real_data.py fields (min_age, max_age, education_levels).
# ═══════════════════════════════════════════════════════

REAL_RULES = {
    "ssc_cgl": {
        "name": "SSC Combined Graduate Level Examination 2026",
        "category": "exams",
        "rules": [{
            "id": "ssc_cgl",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate", "doctorate"], "value_type": "list"},
            ],
        }],
    },
    "ibps_po": {
        "name": "IBPS Probationary Officer 2026",
        "category": "exams",
        "rules": [{
            "id": "ibps_po",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 20, "value_type": "number"},
                {"field": "age", "operator": "lte", "value": 30, "value_type": "number"},
                {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"},
            ],
        }],
    },
    "ibps_clerk": {
        "name": "IBPS Clerk 2026",
        "category": "exams",
        "rules": [{
            "id": "ibps_clerk",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 20, "value_type": "number"},
                {"field": "age", "operator": "lte", "value": 28, "value_type": "number"},
                {"field": "education_level", "operator": "in", "value": ["graduate"], "value_type": "list"},
            ],
        }],
    },
    "upsc_cse": {
        "name": "UPSC Civil Services Examination 2026",
        "category": "exams",
        "rules": [{
            "id": "upsc_cse",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 21, "value_type": "number"},
                {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate", "doctorate"], "value_type": "list"},
            ],
        }],
    },
    "rrb_ntpc": {
        "name": "RRB NTPC 2026",
        "category": "exams",
        "rules": [{
            "id": "rrb_ntpc",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                {"field": "age", "operator": "lte", "value": 33, "value_type": "number"},
                {"field": "education_level", "operator": "in", "value": ["12th", "graduate", "postgraduate"], "value_type": "list"},
            ],
        }],
    },
    "rrb_group_d": {
        "name": "RRB Group D 2026",
        "category": "exams",
        "rules": [{
            "id": "rrb_group_d",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                {"field": "age", "operator": "lte", "value": 33, "value_type": "number"},
                {"field": "education_level", "operator": "in", "value": ["10th", "12th"], "value_type": "list"},
            ],
        }],
    },
    "stand_up_india": {
        "name": "Stand-Up India Scheme",
        "category": "schemes",
        "rules": [{
            "id": "stand_up_india",
            "logic": "OR",
            "conditions": [
                {"field": "category", "operator": "in", "value": ["sc", "st"], "value_type": "list"},
            ],
        }],
    },
    "pm_kisan": {
        "name": "PM-KISAN Samman Nidhi",
        "category": "schemes",
        "rules": [{
            "id": "pm_kisan",
            "logic": "AND",
            "conditions": [
                {"field": "has_business", "operator": "eq", "value": True, "value_type": "boolean"},
            ],
        }],
    },
    "pmfby": {
        "name": "Pradhan Mantri Fasal Bima Yojana",
        "category": "schemes",
        "rules": [{
            "id": "pmfby",
            "logic": "AND",
            "conditions": [
                {"field": "has_business", "operator": "eq", "value": True, "value_type": "boolean"},
            ],
        }],
    },
    "mudra_loan": {
        "name": "Pradhan Mantri Mudra Yojana",
        "category": "schemes",
        "rules": [{
            "id": "mudra_loan",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
            ],
        }],
    },
    "food_processing": {
        "name": "PMFME - Food Processing",
        "category": "business",
        "rules": [{
            "id": "food_processing",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                {"field": "interests", "operator": "contains", "value": "business", "value_type": "string"},
            ],
        }],
    },
}


def get_all_rules():
    """Return all rules as a list for the eligibility engine."""
    all_rules = []
    for opp_id, opp in REAL_RULES.items():
        for rule in opp["rules"]:
            rule_copy = dict(rule)
            rule_copy["opportunity_name"] = opp["name"]
            rule_copy["opportunity_category"] = opp["category"]
            all_rules.append(rule_copy)
    return all_rules


def get_rules_by_category(category: str):
    """Return rules filtered by category."""
    return [
        rule for rule in get_all_rules()
        if rule["opportunity_category"] == category
    ]
