"""
Real-data test cases with representative profiles.

Tests matching against the actual opportunity dataset from real_data.py.
Each profile represents a typical user persona.
"""

import pytest
from datetime import date, timedelta

from app.services.eligibility_engine import evaluate_eligibility
from app.services.relevance_service import calculate_relevance, rank_results
from app.services.deadline_service import classify_deadline
from app.services.profile_completeness import calculate_profile_completeness


# ═══════════════════════════════════════════════════════
# REPRESENTATIVE PROFILES
# ═══════════════════════════════════════════════════════

PROFILES = {
    "young_graduate": {
        "name": "Young Graduate (Punjab)",
        "date_of_birth": "2002-05-15",
        "state": "Punjab",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "student",
        "has_business": False,
        "interests": ["exams", "schemes"],
    },
    "mid_career_professional": {
        "name": "Mid-Career Professional (Maharashtra)",
        "date_of_birth": "1990-03-20",
        "state": "Maharashtra",
        "education_level": "postgraduate",
        "category": "general",
        "employment_status": "employed",
        "interests": ["exams"],
    },
    "sc_candidate": {
        "name": "SC Candidate (Bihar)",
        "date_of_birth": "1998-11-10",
        "state": "Bihar",
        "education_level": "graduate",
        "category": "sc",
        "employment_status": "looking_for_work",
        "interests": ["exams", "schemes"],
    },
    "aspiring_entrepreneur": {
        "name": "Aspiring Entrepreneur (Karnataka)",
        "date_of_birth": "1995-07-22",
        "state": "Karnataka",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "self_employed",
        "has_business": False,
        "business_stage": "exploring",
        "business_industries": ["food", "technology"],
        "interests": ["business", "schemes"],
    },
    "established_business_owner": {
        "name": "Established Business Owner (Gujarat)",
        "date_of_birth": "1985-01-30",
        "state": "Gujarat",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "business_owner",
        "has_business": True,
        "business_stage": "operating",
        "business_industries": ["manufacturing"],
        "business_capital": "10l_25l",
        "interests": ["business", "schemes"],
    },
    "older_candidate": {
        "name": "Older Candidate (Tamil Nadu)",
        "date_of_birth": "1975-06-15",
        "state": "Tamil Nadu",
        "education_level": "postgraduate",
        "category": "obc",
        "employment_status": "employed",
        "interests": ["exams"],
    },
    "minimum_profile": {
        "name": "Minimum Profile (No details)",
        "interests": ["exams"],
    },
    "full_profile": {
        "name": "Full Profile (All fields)",
        "date_of_birth": "1999-09-01",
        "state": "Rajasthan",
        "education_level": "graduate",
        "category": "obc",
        "employment_status": "student",
        "has_business": False,
        "interests": ["exams", "schemes", "business"],
    },
}


# ═══════════════════════════════════════════════════════
# RULES DERIVED FROM real_data.py
# ═══════════════════════════════════════════════════════

RULES = {
    "ssc_cgl": {
        "name": "SSC CGL",
        "rules": [
            {
                "id": "ssc_cgl",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate", "doctorate"], "value_type": "list"},
                ],
            }
        ],
    },
    "ibps_po": {
        "name": "IBPS PO",
        "rules": [
            {
                "id": "ibps_po",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 20, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 30, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"},
                ],
            }
        ],
    },
    "upsc_cse": {
        "name": "UPSC CSE",
        "rules": [
            {
                "id": "upsc_cse",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 21, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate", "doctorate"], "value_type": "list"},
                ],
            }
        ],
    },
    "pm_kisan": {
        "name": "PM-KISAN",
        "rules": [
            {
                "id": "pmkisan",
                "logic": "AND",
                "conditions": [
                    {"field": "has_business", "operator": "eq", "value": True, "value_type": "boolean"},
                ],
            }
        ],
    },
    "stand_up_india": {
        "name": "Stand-Up India",
        "rules": [
            {
                "id": "standup",
                "logic": "OR",
                "conditions": [
                    {"field": "category", "operator": "in", "value": ["sc", "st"], "value_type": "list"},
                ],
            }
        ],
    },
    "mudra_loan": {
        "name": "Mudra Loan",
        "rules": [
            {
                "id": "mudra",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                ],
            }
        ],
    },
}


# ═══════════════════════════════════════════════════════
# TEST CASES
# ═══════════════════════════════════════════════════════


class TestRealDataMatching:
    """Test matching against real opportunity rules."""

    def test_young_graduate_ssc_cgl(self):
        """Young graduate should match SSC CGL."""
        profile = PROFILES["young_graduate"]
        rules = RULES["ssc_cgl"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match", f"Expected likely_match, got {result.status}"
        assert result.matched is True

    def test_young_graduate_ibps_po_age_too_low(self):
        """Young graduate (age ~24) should match IBPS PO (age 20-30)."""
        profile = PROFILES["young_graduate"]
        rules = RULES["ibps_po"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_mid_career_ssc_cgl(self):
        """Mid-career professional (age ~36) should NOT match SSC CGL (max 32)."""
        profile = PROFILES["mid_career_professional"]
        rules = RULES["ssc_cgl"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"

    def test_sc_candidate_stand_up_india(self):
        """SC candidate should match Stand-Up India."""
        profile = PROFILES["sc_candidate"]
        rules = RULES["stand_up_india"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_general_candidate_stand_up_india(self):
        """General category candidate should NOT match Stand-Up India."""
        profile = PROFILES["young_graduate"]  # category: general
        rules = RULES["stand_up_india"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"

    def test_entrepreneur_mudra_loan(self):
        """Aspiring entrepreneur (age ~31) should match Mudra Loan."""
        profile = PROFILES["aspiring_entrepreneur"]
        rules = RULES["mudra_loan"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_business_owner_pm_kisan(self):
        """Business owner should match PM-KISAN."""
        profile = PROFILES["established_business_owner"]
        rules = RULES["pm_kisan"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_non_farmer_pm_kisan(self):
        """Non-farmer (no business) should not match PM-KISAN."""
        profile = PROFILES["young_graduate"]  # has_business: False
        rules = RULES["pm_kisan"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"

    def test_older_candidate_upsc_cse(self):
        """Older candidate (age ~51) should NOT match UPSC CSE (max 32)."""
        profile = PROFILES["older_candidate"]
        rules = RULES["upsc_cse"]["rules"]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"

    def test_minimum_profile_insufficient(self):
        """Minimum profile should have insufficient information for most exams."""
        profile = PROFILES["minimum_profile"]
        rules = RULES["ssc_cgl"]["rules"]
        result = evaluate_eligibility(profile, rules)
        # Should be insufficient or potential (no age, no education)
        assert result.status in ("insufficient_information", "potential_match")

    def test_full_profile_matches_many(self):
        """Full profile should match multiple opportunities."""
        profile = PROFILES["full_profile"]
        
        ssc = evaluate_eligibility(profile, RULES["ssc_cgl"]["rules"])
        upsc = evaluate_eligibility(profile, RULES["upsc_cse"]["rules"])
        mudra = evaluate_eligibility(profile, RULES["mudra_loan"]["rules"])
        
        # Should match at least some
        results = [ssc.status, upsc.status, mudra.status]
        likely_count = sum(1 for s in results if s == "likely_match")
        assert likely_count >= 1, f"Expected at least 1 likely_match, got {results}"


class TestRelevanceWithRealProfiles:
    """Test relevance ranking with real profiles."""

    def test_relevance_score_range(self):
        """Relevance scores are between 0 and 1."""
        profile = PROFILES["young_graduate"]
        opp = {"category_slug": "exams", "state_availability": None, "education_levels": ["graduate"]}
        result = calculate_relevance(profile, opp, "likely_match")
        assert 0 <= result["score"] <= 1

    def test_relevance_reasons_are_human_readable(self):
        """Relevance reasons use human-readable text."""
        profile = PROFILES["young_graduate"]
        opp = {"category_slug": "exams", "state_availability": None}
        result = calculate_relevance(profile, opp, "likely_match")
        for reason in result["reasons"]:
            assert "text" in reason
            assert len(reason["text"]) > 0
            # Should not contain raw JSON
            assert "{" not in reason["text"]

    def test_ranking_preserves_eligibility_order(self):
        """Ranking puts likely_match before potential_match."""
        results = [
            {"eligibility": {"status": "potential_match"}, "relevance": {"score": 0.9}},
            {"eligibility": {"status": "likely_match"}, "relevance": {"score": 0.5}},
        ]
        ranked = rank_results(results)
        assert ranked[0]["eligibility"]["status"] == "likely_match"
        assert ranked[1]["eligibility"]["status"] == "potential_match"


class TestDeadlineWithRealDates:
    """Test deadline classification with realistic dates."""

    def test_ssc_cgl_deadline(self):
        """SSC CGL with future deadline → open."""
        closing = date.today() + timedelta(days=30)
        result = classify_deadline(closing_date=closing)
        assert result["status"] == "open"
        assert result["days_remaining"] == 30

    def test_closing_tomorrow(self):
        """Deadline tomorrow → closing_soon."""
        closing = date.today() + timedelta(days=1)
        result = classify_deadline(closing_date=closing)
        assert result["status"] == "closing_soon"
        assert result["days_remaining"] == 1

    def test_past_deadline(self):
        """Past deadline → closed."""
        closing = date.today() - timedelta(days=5)
        result = classify_deadline(closing_date=closing)
        assert result["status"] == "closed"


class TestProfileCompletenessWithRealProfiles:
    """Test profile completeness with real profiles."""

    def test_young_graduate_completeness(self):
        """Young graduate has reasonable completeness for exams."""
        profile = PROFILES["young_graduate"]
        result = calculate_profile_completeness(profile)
        assert result["percentage"] > 60

    def test_minimum_profile_completeness(self):
        """Minimum profile has low completeness."""
        profile = PROFILES["minimum_profile"]
        result = calculate_profile_completeness(profile)
        assert result["percentage"] < 30

    def test_full_profile_completeness(self):
        """Full profile has high completeness."""
        profile = PROFILES["full_profile"]
        result = calculate_profile_completeness(profile)
        assert result["percentage"] >= 69

    def test_business_profile_completeness(self):
        """Business profile completeness focuses on business fields."""
        profile = PROFILES["established_business_owner"]
        result = calculate_profile_completeness(profile)
        assert result["percentage"] > 60
        # Should have business fields
        filled = result["filled_fields"]
        assert "has_business" in filled or "business_stage" in filled


# ═══════════════════════════════════════════════════════
# EDGE CASES
# ═══════════════════════════════════════════════════════


class TestEdgeCases:
    """Test edge cases and unusual inputs."""

    def test_empty_rules(self):
        """Empty rules → insufficient_information."""
        result = evaluate_eligibility({"state": "Punjab"}, [])
        assert result.status == "insufficient_information"

    def test_empty_profile(self):
        """Empty profile with rules → insufficient_information or potential."""
        rules = [{"id": "r1", "logic": "AND", "conditions": [{"field": "age", "operator": "gte", "value": 18}]}]
        result = evaluate_eligibility({}, rules)
        assert result.status == "insufficient_information"

    def test_invalid_date_format(self):
        """Invalid date format handled gracefully."""
        profile = {"date_of_birth": "not-a-date"}
        rules = [{"id": "r1", "logic": "AND", "conditions": [{"field": "age", "operator": "gte", "value": 18}]}]
        result = evaluate_eligibility(profile, rules)
        # Should not crash, may be insufficient_information
        assert result.status in ("insufficient_information", "potential_match", "not_matched")

    def test_none_values(self):
        """None values handled gracefully."""
        profile = {"state": None, "education_level": None}
        rules = [{"id": "r1", "logic": "AND", "conditions": [{"field": "state", "operator": "eq", "value": "Punjab"}]}]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "insufficient_information"

    def test_unexpected_operator(self):
        """Unknown operator handled gracefully."""
        profile = {"age": 25}
        condition = {"field": "age", "operator": "unknown_op", "value": 18}
        from app.services.eligibility_engine import evaluate_condition
        result = evaluate_condition(profile, condition)
        assert result.unknown is True
