"""
Tests for Phase 7: Eligibility, Ranking, Deadline Classification,
Profile Completeness, Follow-Up Suggestions, and Real-Data Matching.
"""

import pytest
from datetime import date, datetime, timedelta
from typing import Dict, List

from app.services.eligibility_engine import (
    evaluate_eligibility,
    evaluate_condition,
    evaluate_rule,
    get_profile_value,
)
from app.services.relevance_service import (
    calculate_relevance,
    rank_results,
    _calculate_age,
)
from app.services.deadline_service import classify_deadline, get_today_ist
from app.services.profile_completeness import (
    calculate_profile_completeness,
    get_missing_fields_summary,
)
from app.services.followup_service import identify_follow_ups, get_smart_prompt


# ═══════════════════════════════════════════════════════
# ELIGIBILITY ENGINE TESTS
# ═══════════════════════════════════════════════════════


class TestEligibilitySemantics:
    """Test that eligibility statuses are correctly distinguished."""

    def test_all_rules_pass_likely_match(self):
        """All rules pass → likely_match."""
        profile = {"date_of_birth": "2000-01-01", "education_level": "graduate", "state": "Punjab"}
        rules = [
            {
                "id": "r1",
                "description": "Age and education",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"
        assert result.matched is True
        assert result.confidence in ("high", "medium")

    def test_critical_field_unknown_insufficient(self):
        """Critical field unknown → insufficient_information (NOT not_matched)."""
        profile = {"education_level": "graduate"}  # Missing date_of_birth
        rules = [
            {
                "id": "r1",
                "description": "Age requirement",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "insufficient_information"
        assert result.matched is False
        assert len(result.unknown_requirements) > 0

    def test_hard_fail_not_matched(self):
        """Explicit failure → not_matched (NOT insufficient_information)."""
        profile = {"date_of_birth": "1970-01-01"}  # Age ~56, too old
        rules = [
            {
                "id": "r1",
                "description": "Age requirement",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"
        assert result.matched is False
        assert len(result.failed_requirements) > 0
        assert len(result.unknown_requirements) == 0

    def test_partial_match_with_unknown_potential(self):
        """Some pass, some unknown → potential_match."""
        profile = {"education_level": "graduate"}  # Missing age
        rules = [
            {
                "id": "r1",
                "description": "Age and education",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "potential_match"
        assert result.matched is True
        assert len(result.reasons) > 0
        assert len(result.unknown_requirements) > 0

    def test_no_rules_returns_potential(self):
        """No rules available → insufficient_information with low confidence."""
        result = evaluate_eligibility({"state": "Punjab"}, [])
        assert result.status == "insufficient_information"
        assert result.confidence == "low"

    def test_not_matched_cannot_become_likely_via_ranking(self):
        """Verify not_matched stays not_matched regardless of ranking."""
        profile = {"date_of_birth": "1970-01-01"}
        rules = [
            {
                "id": "r1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "lte", "value": 30, "value_type": "number"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"

        # Ranking should not override this
        opp_fields = {"category_slug": "exams", "tags": ["exams"]}
        relevance = calculate_relevance(profile, opp_fields, result.status)
        assert relevance["score"] == 0.0  # Score zeroed for not_matched


class TestConditionEvaluation:
    """Test individual condition evaluation."""

    def test_eq_operator(self):
        profile = {"category": "general"}
        condition = {"field": "category", "operator": "eq", "value": "general"}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_in_operator(self):
        profile = {"education_level": "graduate"}
        condition = {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_in_operator_fails(self):
        profile = {"education_level": "10th"}
        condition = {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]}
        result = evaluate_condition(profile, condition)
        assert result.passed is False
        assert result.unknown is False

    def test_unknown_field(self):
        profile = {}
        condition = {"field": "income", "operator": "gte", "value": 100000}
        result = evaluate_condition(profile, condition)
        assert result.passed is False
        assert result.unknown is True
        assert "not provided" in result.message.lower() or "was not provided" in result.message.lower()

    def test_age_calculation(self):
        profile = {"date_of_birth": "2000-01-01"}
        value, is_present = get_profile_value(profile, "age")
        assert is_present is True
        assert isinstance(value, int)
        assert value >= 25  # 2026 - 2000 = 26

    def test_age_unknown(self):
        profile = {}
        value, is_present = get_profile_value(profile, "age")
        assert is_present is False
        assert value is None


class TestRuleLogic:
    """Test AND/OR rule logic."""

    def test_and_all_pass(self):
        profile = {"date_of_birth": "2001-06-15", "education_level": "graduate"}
        rule = {
            "id": "r1",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "eq", "value": "graduate"},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is True

    def test_and_one_fails(self):
        profile = {"date_of_birth": "2001-06-15", "education_level": "10th"}
        rule = {
            "id": "r1",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "eq", "value": "graduate"},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is False

    def test_or_one_passes(self):
        profile = {"category": "sc"}
        rule = {
            "id": "r1",
            "logic": "OR",
            "conditions": [
                {"field": "category", "operator": "in", "value": ["sc", "st"]},
                {"field": "category", "operator": "eq", "value": "general"},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is True

    def test_or_all_fail(self):
        profile = {"category": "obc"}
        rule = {
            "id": "r1",
            "logic": "OR",
            "conditions": [
                {"field": "category", "operator": "in", "value": ["sc", "st"]},
                {"field": "category", "operator": "eq", "value": "general"},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is False


# ═══════════════════════════════════════════════════════
# RELEVANCE SERVICE TESTS
# ═══════════════════════════════════════════════════════


class TestRelevance:
    """Test ranking is separate from eligibility."""

    def test_relevance_calculation(self):
        """Relevance produces a score and reasons."""
        profile = {"interests": ["exams"], "state": "Punjab", "education_level": "graduate"}
        opp = {"category_slug": "exams", "state_availability": None, "education_levels": ["graduate"]}
        result = calculate_relevance(profile, opp, "likely_match")
        assert "score" in result
        assert "reasons" in result
        assert 0 <= result["score"] <= 1

    def test_category_interest_match(self):
        """Matching category interest gives positive reason."""
        profile = {"interests": ["exams"]}
        opp = {"category_slug": "exams"}
        result = calculate_relevance(profile, opp, "likely_match")
        reasons = [r["type"] for r in result["reasons"]]
        assert "category_interest" in reasons

    def test_category_interest_mismatch(self):
        """Non-matching category gives no category reason."""
        profile = {"interests": ["exams"]}
        opp = {"category_slug": "business"}
        result = calculate_relevance(profile, opp, "likely_match")
        reasons = [r["type"] for r in result["reasons"]]
        assert "category_interest" not in reasons

    def test_state_match_all_states(self):
        """State availability None means all states."""
        profile = {"interests": [], "state": "Punjab"}
        opp = {"category_slug": "exams", "state_availability": None}
        result = calculate_relevance(profile, opp, "likely_match")
        reasons = [r["type"] for r in result["reasons"]]
        assert "state_match" in reasons

    def test_state_match_specific(self):
        """Specific state match."""
        profile = {"interests": [], "state": "Maharashtra"}
        opp = {"category_slug": "exams", "state_availability": ["Maharashtra", "Karnataka"]}
        result = calculate_relevance(profile, opp, "likely_match")
        reasons = [r["type"] for r in result["reasons"]]
        assert "state_match" in reasons

    def test_ranking_does_not_override_eligibility(self):
        """not_matched gets score 0 regardless of relevance signals."""
        profile = {"interests": ["exams"], "state": "Punjab"}
        opp = {"category_slug": "exams", "state_availability": None}
        result = calculate_relevance(profile, opp, "not_matched")
        assert result["score"] == 0.0

    def test_insufficient_information_lower_score(self):
        """insufficient_information gets score penalty."""
        profile = {"interests": ["exams"]}
        opp = {"category_slug": "exams"}
        r1 = calculate_relevance(profile, opp, "likely_match")
        r2 = calculate_relevance(profile, opp, "insufficient_information")
        assert r2["score"] < r1["score"]

    def test_rank_results_sorting(self):
        """rank_results sorts by eligibility group then relevance."""
        results = [
            {"eligibility": {"status": "potential_match"}, "relevance": {"score": 0.8}},
            {"eligibility": {"status": "likely_match"}, "relevance": {"score": 0.6}},
            {"eligibility": {"status": "likely_match"}, "relevance": {"score": 0.9}},
            {"eligibility": {"status": "not_matched"}, "relevance": {"score": 0.5}},
        ]
        ranked = rank_results(results)
        statuses = [r["eligibility"]["status"] for r in ranked]
        # likely_match should come before potential_match
        assert statuses.index("likely_match") < statuses.index("potential_match")
        # not_matched should be last
        assert statuses[-1] == "not_matched"


# ═══════════════════════════════════════════════════════
# DEADLINE SERVICE TESTS
# ═══════════════════════════════════════════════════════


class TestDeadlineClassification:
    """Test deadline classification logic."""

    def test_no_dates(self):
        """No dates → date_unknown."""
        result = classify_deadline()
        assert result["status"] == "date_unknown"
        assert "not announced" in result["label"].lower() or "not available" in result["label"].lower()

    def test_closed(self):
        """Past closing date → closed."""
        closing = date.today() - timedelta(days=10)
        result = classify_deadline(closing_date=closing)
        assert result["status"] == "closed"
        assert result["days_remaining"] < 0

    def test_closing_today(self):
        """Closing today → closing_soon."""
        result = classify_deadline(closing_date=date.today())
        assert result["status"] == "closing_soon"
        assert result["days_remaining"] == 0

    def test_closing_soon(self):
        """Closing within 7 days → closing_soon."""
        closing = date.today() + timedelta(days=5)
        result = classify_deadline(closing_date=closing)
        assert result["status"] == "closing_soon"
        assert result["days_remaining"] == 5

    def test_open(self):
        """Closing > 7 days away → open."""
        closing = date.today() + timedelta(days=30)
        result = classify_deadline(closing_date=closing)
        assert result["status"] == "open"
        assert result["days_remaining"] == 30

    def test_upcoming(self):
        """Opening date in future → upcoming."""
        opening = date.today() + timedelta(days=15)
        closing = date.today() + timedelta(days=45)
        result = classify_deadline(opening_date=opening, closing_date=closing)
        assert result["status"] == "upcoming"

    def test_only_exam_date(self):
        """Only exam date → open with exam info."""
        exam = date.today() + timedelta(days=60)
        result = classify_deadline(exam_date=exam)
        assert result["status"] == "open"
        assert "exam" in result["detail"].lower()

    def test_days_remaining_calculated(self):
        """Days remaining is correctly calculated."""
        closing = date.today() + timedelta(days=14)
        result = classify_deadline(closing_date=closing)
        assert result["days_remaining"] == 14


# ═══════════════════════════════════════════════════════
# PROFILE COMPLETENESS TESTS
# ═══════════════════════════════════════════════════════


class TestProfileCompleteness:
    """Test profile completeness calculation."""

    def test_empty_profile(self):
        """Empty profile has 0% completeness."""
        result = calculate_profile_completeness({})
        assert result["percentage"] == 0
        assert len(result["missing_fields"]) > 0

    def test_full_exam_profile(self):
        """Full exam profile has high completeness."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": "2000-01-01",
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
        }
        result = calculate_profile_completeness(profile)
        assert result["percentage"] > 80

    def test_full_business_profile(self):
        """Full business profile has high completeness."""
        profile = {
            "interests": ["business"],
            "has_business": True,
            "business_stage": "planning",
            "business_industries": ["food"],
            "business_capital": "5l_10l",
            "state": "Maharashtra",
        }
        result = calculate_profile_completeness(profile)
        assert result["percentage"] > 80

    def test_exam_user_not_penalized_for_business(self):
        """Exam-only user not penalized for missing business fields."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": "2000-01-01",
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
        }
        result = calculate_profile_completeness(profile)
        # Should not have business fields in missing
        missing_fields = [f["field"] for f in result["missing_fields"]]
        assert "business_stage" not in missing_fields
        assert "business_capital" not in missing_fields

    def test_category_breakdown(self):
        """Category breakdown shows per-category completeness."""
        profile = {
            "interests": ["exams", "schemes"],
            "date_of_birth": "2000-01-01",
            "state": "Punjab",
            "education_level": "graduate",
        }
        result = calculate_profile_completeness(profile)
        assert "exams" in result["category_breakdown"]
        assert "schemes" in result["category_breakdown"]

    def test_missing_fields_summary(self):
        """Missing fields summary generates useful text."""
        profile = {"interests": ["exams"]}
        summary = get_missing_fields_summary(profile)
        assert isinstance(summary, str)
        assert len(summary) > 0


# ═══════════════════════════════════════════════════════
# FOLLOW-UP SERVICE TESTS
# ═══════════════════════════════════════════════════════


class TestFollowUps:
    """Test smart follow-up suggestions."""

    def test_follow_ups_from_insufficient(self):
        """Follow-ups identify fields from insufficient_information results."""
        profile = {"interests": ["exams"]}
        insufficient = [
            {
                "opportunity": {"name": "SSC CGL"},
                "unknown_requirements": [
                    {"field": "date_of_birth", "message": "Age not provided"},
                ],
            }
        ]
        result = identify_follow_ups(profile, insufficient, [])
        assert result["unlock_count"] > 0
        assert len(result["suggestions"]) > 0

    def test_follow_ups_empty_when_no_unknowns(self):
        """No follow-ups when no unknown fields."""
        profile = {"interests": ["exams"]}
        result = identify_follow_ups(profile, [], [])
        assert result["unlock_count"] == 0

    def test_smart_prompt(self):
        """Smart prompt returns most valuable missing field."""
        profile = {}
        all_unknown = [
            {"field": "date_of_birth", "message": "..."},
            {"field": "date_of_birth", "message": "..."},
            {"field": "state", "message": "..."},
        ]
        prompt = get_smart_prompt(profile, all_unknown)
        assert prompt is not None
        assert prompt["field"] == "date_of_birth"  # Most common


# ═══════════════════════════════════════════════════════
# CATEGORY-SPECIFIC MATCHING TESTS
# ═══════════════════════════════════════════════════════


class TestCategoryMatching:
    """Test category-specific matching logic."""

    def test_exam_matching_uses_age_education(self):
        """Exam matching considers age and education."""
        profile = {"date_of_birth": "2000-01-01", "education_level": "graduate"}
        rules = [
            {
                "id": "r1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_scheme_matching_uses_state_category(self):
        """Scheme matching considers state and category."""
        profile = {"state": "Punjab", "category": "sc"}
        rules = [
            {
                "id": "r1",
                "logic": "AND",
                "conditions": [
                    {"field": "state", "operator": "in", "value": ["Punjab", "Haryana"], "value_type": "list"},
                    {"field": "category", "operator": "in", "value": ["sc", "st"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_business_matching_uses_industry_stage(self):
        """Business matching considers industry and stage."""
        profile = {"business_industries": ["food"], "business_stage": "planning"}
        rules = [
            {
                "id": "r1",
                "logic": "AND",
                "conditions": [
                    {"field": "business_industries", "operator": "contains", "value": "food", "value_type": "string"},
                    {"field": "business_stage", "operator": "in", "value": ["planning", "operating"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"


# ═══════════════════════════════════════════════════════
# REAL-DATA TEST CASES
# ═══════════════════════════════════════════════════════


class TestRealDataProfiles:
    """Test matching with representative profiles against real data rules."""

    def test_young_graduate_punjab(self):
        """Young graduate from Punjab should match SSC CGL type exams."""
        profile = {
            "date_of_birth": "2000-01-01",
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
            "interests": ["exams"],
        }
        rules = [
            {
                "id": "ssc_cgl",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate", "doctorate"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_older_candidate_over_age_limit(self):
        """Candidate over age limit → not_matched."""
        profile = {
            "date_of_birth": "1985-01-01",  # Age ~41
            "state": "Punjab",
            "education_level": "graduate",
        }
        rules = [
            {
                "id": "ssc_cgl",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"

    def test_farmer_for_pmkisan(self):
        """Farmer with business should match PM-KISAN type scheme."""
        profile = {"has_business": True, "interests": ["schemes"]}
        rules = [
            {
                "id": "pmkisan",
                "logic": "AND",
                "conditions": [
                    {"field": "has_business", "operator": "eq", "value": True, "value_type": "boolean"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"

    def test_missing_age_for_exam(self):
        """Missing age for exam → insufficient_information."""
        profile = {"education_level": "graduate", "state": "Punjab"}
        rules = [
            {
                "id": "exam_rule",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "potential_match"  # education passes, age unknown

    def test_wrong_state_for_scheme(self):
        """Wrong state for state-specific scheme → not_matched."""
        profile = {"state": "Karnataka"}
        rules = [
            {
                "id": "state_scheme",
                "logic": "AND",
                "conditions": [
                    {"field": "state", "operator": "in", "value": ["Punjab", "Haryana"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"

    def test_business_owner_food_industry(self):
        """Business owner in food industry matches food processing opportunities."""
        profile = {
            "has_business": True,
            "business_stage": "operating",
            "business_industries": ["food"],
            "interests": ["business"],
        }
        opp_fields = {
            "category_slug": "business",
            "business_industries": ["food"],
            "business_stages": ["operating", "expanding"],
        }
        relevance = calculate_relevance(profile, opp_fields, "likely_match")
        reasons = [r["type"] for r in relevance["reasons"]]
        assert "business_industry_match" in reasons
        assert "business_stage_match" in reasons


# ═══════════════════════════════════════════════════════
# EXPLANATION GENERATION TESTS
# ═══════════════════════════════════════════════════════


class TestExplanationGeneration:
    """Test that explanations are human-readable."""

    def test_likely_match_explanation(self):
        """Likely match has positive explanation."""
        profile = {"date_of_birth": "2000-01-01", "education_level": "graduate"}
        rules = [
            {
                "id": "r1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    {"field": "education_level", "operator": "in", "value": ["graduate"], "value_type": "list"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert "eligible" in result.explanation.lower() or "may be eligible" in result.explanation.lower()
        # Should NOT contain raw JSON
        assert "{" not in result.explanation

    def test_insufficient_info_explanation(self):
        """Insufficient info mentions missing information."""
        profile = {"education_level": "graduate"}
        rules = [
            {
                "id": "r1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert "information" in result.explanation.lower() or "missing" in result.explanation.lower()

    def test_not_matched_explanation(self):
        """Not matched explains the issue."""
        profile = {"date_of_birth": "1970-01-01"}
        rules = [
            {
                "id": "r1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "lte", "value": 30, "value_type": "number"},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert len(result.explanation) > 0
        assert "{" not in result.explanation
