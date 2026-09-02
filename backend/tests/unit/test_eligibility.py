"""
Tests for the eligibility engine.
"""

import pytest
from datetime import date

from app.services.eligibility_engine import (
    evaluate_condition,
    evaluate_rule,
    evaluate_eligibility,
    get_profile_value,
)


class TestGetProfileValue:
    """Tests for get_profile_value function."""

    def test_get_existing_field(self):
        profile = {"state": "Punjab", "age": 21}
        value, is_present = get_profile_value(profile, "state")
        assert value == "Punjab"
        assert is_present is True

    def test_get_missing_field(self):
        profile = {"state": "Punjab"}
        value, is_present = get_profile_value(profile, "age")
        assert value is None
        assert is_present is False

    def test_get_age_from_dob(self):
        profile = {"date_of_birth": "2000-01-01"}
        value, is_present = get_profile_value(profile, "age")
        assert is_present is True
        assert isinstance(value, int)
        assert value >= 25  # Born in 2000, should be at least 25

    def test_get_age_missing_dob(self):
        profile = {}
        value, is_present = get_profile_value(profile, "age")
        assert value is None
        assert is_present is False

    def test_get_age_with_date_object(self):
        profile = {"date_of_birth": date(2000, 6, 15)}
        value, is_present = get_profile_value(profile, "age")
        assert is_present is True
        assert isinstance(value, int)


class TestEvaluateCondition:
    """Tests for evaluate_condition function."""

    def test_eq_pass(self):
        profile = {"state": "Punjab"}
        condition = {"field": "state", "operator": "eq", "value": "Punjab"}
        result = evaluate_condition(profile, condition)
        assert result.passed is True
        assert result.unknown is False

    def test_eq_fail(self):
        profile = {"state": "Punjab"}
        condition = {"field": "state", "operator": "eq", "value": "Haryana"}
        result = evaluate_condition(profile, condition)
        assert result.passed is False
        assert result.unknown is False

    def test_neq_pass(self):
        profile = {"category": "general"}
        condition = {"field": "category", "operator": "neq", "value": "sc"}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_neq_fail(self):
        profile = {"category": "sc"}
        condition = {"field": "category", "operator": "neq", "value": "sc"}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_gt_pass(self):
        profile = {"date_of_birth": "2005-06-15"}
        condition = {"field": "age", "operator": "gt", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_gt_fail(self):
        profile = {"date_of_birth": "2009-06-15"}
        condition = {"field": "age", "operator": "gt", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_gte_pass(self):
        profile = {"date_of_birth": "2008-06-15"}
        condition = {"field": "age", "operator": "gte", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_gte_fail(self):
        profile = {"date_of_birth": "2009-06-15"}
        condition = {"field": "age", "operator": "gte", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_lt_pass(self):
        profile = {"date_of_birth": "2009-06-15"}
        condition = {"field": "age", "operator": "lt", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_lt_fail(self):
        profile = {"date_of_birth": "2008-06-15"}
        condition = {"field": "age", "operator": "lt", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_lte_pass(self):
        profile = {"date_of_birth": "2008-06-15"}
        condition = {"field": "age", "operator": "lte", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_lte_fail(self):
        profile = {"date_of_birth": "2007-06-15"}
        condition = {"field": "age", "operator": "lte", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_in_pass(self):
        profile = {"education_level": "graduate"}
        condition = {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_in_fail(self):
        profile = {"education_level": "10th"}
        condition = {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_nin_pass(self):
        profile = {"employment_status": "student"}
        condition = {"field": "employment_status", "operator": "nin", "value": ["retired", "homemaker"]}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_nin_fail(self):
        profile = {"employment_status": "retired"}
        condition = {"field": "employment_status", "operator": "nin", "value": ["retired", "homemaker"]}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_contains_pass(self):
        profile = {"education_stream": "B.Com Commerce"}
        condition = {"field": "education_stream", "operator": "contains", "value": "commerce"}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_contains_fail(self):
        profile = {"education_stream": "B.Sc Science"}
        condition = {"field": "education_stream", "operator": "contains", "value": "commerce"}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_between_pass(self):
        profile = {"date_of_birth": "2001-06-15"}
        condition = {"field": "age", "operator": "between", "value": [18, 30]}
        result = evaluate_condition(profile, condition)
        assert result.passed is True

    def test_between_fail(self):
        profile = {"date_of_birth": "1991-06-15"}
        condition = {"field": "age", "operator": "between", "value": [18, 30]}
        result = evaluate_condition(profile, condition)
        assert result.passed is False

    def test_unknown_field(self):
        profile = {}
        condition = {"field": "age", "operator": "gte", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is False
        assert result.unknown is True

    def test_unknown_operator(self):
        profile = {"date_of_birth": "2005-06-15"}
        condition = {"field": "age", "operator": "unknown_op", "value": 18}
        result = evaluate_condition(profile, condition)
        assert result.passed is False
        assert result.unknown is True


class TestEvaluateRule:
    """Tests for evaluate_rule function."""

    def test_rule_and_all_pass(self):
        profile = {"date_of_birth": "2005-06-15", "education_level": "graduate"}
        rule = {
            "id": "rule1",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is True
        assert result.unknown is False

    def test_rule_and_one_fail(self):
        profile = {"date_of_birth": "2009-06-15", "education_level": "graduate"}
        rule = {
            "id": "rule1",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is False
        assert result.unknown is False

    def test_rule_and_unknown(self):
        profile = {"education_level": "graduate"}
        rule = {
            "id": "rule1",
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is False
        assert result.unknown is True

    def test_rule_or_one_pass(self):
        profile = {"date_of_birth": "2005-06-15"}
        rule = {
            "id": "rule1",
            "logic": "OR",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "in", "value": ["graduate"]},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is True
        assert result.unknown is False

    def test_rule_or_all_fail(self):
        profile = {"date_of_birth": "2009-06-15", "education_level": "10th"}
        rule = {
            "id": "rule1",
            "logic": "OR",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "in", "value": ["graduate"]},
            ],
        }
        result = evaluate_rule(profile, rule)
        assert result.passed is False
        assert result.unknown is False

    def test_rule_empty_conditions(self):
        profile = {"age": 21}
        rule = {"id": "rule1", "logic": "AND", "conditions": []}
        result = evaluate_rule(profile, rule)
        assert result.passed is True


class TestEvaluateEligibility:
    """Tests for evaluate_eligibility function."""

    def test_likely_match(self):
        profile = {"date_of_birth": "2005-06-15", "education_level": "graduate", "state": "Punjab"}
        rules = [
            {
                "id": "rule1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18},
                    {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"
        assert result.matched is True
        assert result.confidence in ("high", "medium")

    def test_not_matched(self):
        profile = {"date_of_birth": "2009-06-15", "education_level": "10th"}
        rules = [
            {
                "id": "rule1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18},
                    {"field": "education_level", "operator": "in", "value": ["graduate"]},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "not_matched"
        assert result.matched is False

    def test_insufficient_information(self):
        profile = {"state": "Punjab"}
        rules = [
            {
                "id": "rule1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18},
                    {"field": "education_level", "operator": "in", "value": ["graduate"]},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "insufficient_information"
        assert result.matched is False

    def test_no_rules(self):
        profile = {"date_of_birth": "2005-06-15"}
        rules = []
        result = evaluate_eligibility(profile, rules)
        assert result.status == "insufficient_information"
        assert result.matched is False

    def test_multiple_rules_or_logic(self):
        profile = {"date_of_birth": "2005-06-15"}
        rules = [
            {
                "id": "rule1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 25},  # Fails
                ],
            },
            {
                "id": "rule2",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18},  # Passes
                ],
            },
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"
        assert result.matched is True

    def test_explanation_generated(self):
        profile = {"date_of_birth": "2005-06-15", "education_level": "graduate"}
        rules = [
            {
                "id": "rule1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18},
                    {"field": "education_level", "operator": "in", "value": ["graduate"]},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.explanation
        assert "likely eligible" in result.explanation.lower() or "may be eligible" in result.explanation.lower()

    def test_nested_business_rules(self):
        profile = {
            "date_of_birth": "2001-06-15",
            "has_business": True,
            "business_industries": ["food"],
        }
        rules = [
            {
                "id": "rule1",
                "logic": "AND",
                "conditions": [
                    {"field": "age", "operator": "gte", "value": 18},
                    {"field": "has_business", "operator": "eq", "value": True},
                ],
            }
        ]
        result = evaluate_eligibility(profile, rules)
        assert result.status == "likely_match"
