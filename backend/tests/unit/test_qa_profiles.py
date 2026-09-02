"""
Phase 7.5 — Comprehensive QA Validation Tests.

Tests all 10 QA profiles against real rules, edge cases, and system behaviors.
No database required — tests eligibility engine directly with REAL_RULES from qa_profiles.
"""

import pytest
from datetime import date, timedelta

from app.services.eligibility_engine import (
    evaluate_eligibility,
    evaluate_condition,
    get_profile_value,
)
from app.utils.qa_profiles import (
    QA_PROFILES,
    REAL_RULES,
    get_all_rules,
    get_rules_by_category,
)


# ═══════════════════════════════════════════════════════
# QA PROFILE VALIDATION TESTS
# ═══════════════════════════════════════════════════════

class TestProfile01YoungStudent:
    """21-year-old undergraduate student, Punjab, General, interested in exams."""

    def test_exams_age_eligible(self):
        profile = QA_PROFILES["profile_01_young_student"]["profile"]
        all_rules = get_rules_by_category("exams")
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in all_rules}

        # SSC CGL: age 18-32, graduate+ → age passes, education fails (undergraduate)
        # undergraduate is not in [graduate, postgraduate, doctorate] → hard fail → not_matched
        assert results["ssc_cgl"].status == "not_matched"
        # RRB NTPC: age 18-33, 12th/graduate/postgraduate → undergraduate not in list → not_matched
        assert results["rrb_ntpc"].status == "not_matched"

    def test_no_business_rules_match(self):
        profile = QA_PROFILES["profile_01_young_student"]["profile"]
        business_rules = get_rules_by_category("business")
        results = [evaluate_eligibility(profile, [r]) for r in business_rules]
        for r in results:
            assert r.status != "likely_match"

    def test_profile_fields_complete(self):
        profile = QA_PROFILES["profile_01_young_student"]["profile"]
        assert profile["interests"] == ["exams"]
        assert profile["state"] == "Punjab"
        assert profile["education_level"] == "undergraduate"


class TestProfile02BcomGraduate:
    """24-year-old B.Com graduate, Punjab, interested in exams + business."""

    def test_exams_eligible(self):
        profile = QA_PROFILES["profile_02_bcom_graduate"]["profile"]
        exam_rules = get_rules_by_category("exams")
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in exam_rules}

        # SSC CGL: age 18-32, graduate+ → both pass
        assert results["ssc_cgl"].status == "likely_match"
        # IBPS PO: age 20-30, graduate/postgraduate → both pass
        assert results["ibps_po"].status == "likely_match"
        # IBPS Clerk: age 20-28, graduate → both pass
        assert results["ibps_clerk"].status == "likely_match"
        # RRB NTPC: age 18-33, 12th/graduate/postgraduate → both pass
        assert results["rrb_ntpc"].status == "likely_match"

    def test_upsc_eligible(self):
        profile = QA_PROFILES["profile_02_bcom_graduate"]["profile"]
        rule = REAL_RULES["upsc_cse"]["rules"][0]
        result = evaluate_eligibility(profile, [rule])
        assert result.status == "likely_match"

    def test_no_business_rules_without_interest(self):
        profile = QA_PROFILES["profile_02_bcom_graduate"]["profile"]
        # The profile has business interest, but business rules check for interests contains business
        food_rule = REAL_RULES["food_processing"]["rules"][0]
        result = evaluate_eligibility(profile, [food_rule])
        # interests = ["exams", "business"], contains("business") → should pass
        assert result.status == "likely_match"


class TestProfile03EmployedGraduate:
    """28-year-old employed graduate, Maharashtra, interested in schemes."""

    def test_schemes_eligible(self):
        profile = QA_PROFILES["profile_03_employed_graduate"]["profile"]
        scheme_rules = get_rules_by_category("schemes")
        # Should have some scheme matches
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in scheme_rules}

        # Stand-Up India: requires SC/ST → general category → not matched
        assert results["stand_up_india"].status == "not_matched"
        # Mudra Loan: age >= 18 → likely_match
        assert results["mudra_loan"].status == "likely_match"

    def test_exams_not_primary(self):
        profile = QA_PROFILES["profile_03_employed_graduate"]["profile"]
        # Profile has schemes interest, not exams - but let's check if exams would be eligible
        exam_rules = get_rules_by_category("exams")
        eligible_exams = []
        for rule in exam_rules:
            result = evaluate_eligibility(profile, [rule])
            if result.status == "likely_match":
                eligible_exams.append(rule["id"])

        # SSC CGL: age 18-32, graduate → eligible
        assert "ssc_cgl" in eligible_exams
        # IBPS PO: age 20-30, graduate → eligible
        assert "ibps_po" in eligible_exams


class TestProfile04BusinessOwner:
    """35-year-old business owner, Punjab, food industry, interested in business + schemes."""

    def test_food_business_eligible(self):
        profile = QA_PROFILES["profile_04_business_owner"]["profile"]
        food_rule = REAL_RULES["food_processing"]["rules"][0]
        result = evaluate_eligibility(profile, [food_rule])
        # Age 35 >= 18, interests contains "business"
        assert result.status == "likely_match"

    def test_exams_age_limited(self):
        profile = QA_PROFILES["profile_04_business_owner"]["profile"]
        exam_rules = get_rules_by_category("exams")
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in exam_rules}

        # IBPS Clerk: age max 28 → age 35 > 28 → not_matched
        assert results["ibps_clerk"].status == "not_matched"
        # IBPS PO: age max 30 → age 35 > 30 → not_matched
        assert results["ibps_po"].status == "not_matched"
        # SSC CGL: age max 32 → age 35 > 32 → not_matched
        assert results["ssc_cgl"].status == "not_matched"
        # RRB NTPC: age max 33 → age 35 > 33 → not_matched
        assert results["rrb_ntpc"].status == "not_matched"
        # RRB Group D: age max 33 → age 35 > 33 → not_matched
        assert results["rrb_group_d"].status == "not_matched"
        # UPSC CSE: age max 32 → age 35 > 32 → not_matched
        assert results["upsc_cse"].status == "not_matched"

    def test_schemes_eligible(self):
        profile = QA_PROFILES["profile_04_business_owner"]["profile"]
        # Mudra Loan: age >= 18 → likely_match
        mudra_rule = REAL_RULES["mudra_loan"]["rules"][0]
        result = evaluate_eligibility(profile, [mudra_rule])
        assert result.status == "likely_match"

        # PM-KISAN: has_business → likely_match
        pmkisan_rule = REAL_RULES["pm_kisan"]["rules"][0]
        result = evaluate_eligibility(profile, [pmkisan_rule])
        assert result.status == "likely_match"


class TestProfile05AspiringFoodEntrepreneur:
    """25-year-old planning food business, Punjab, limited capital."""

    def test_food_business_eligible(self):
        profile = QA_PROFILES["profile_05_aspiring_food_entrepreneur"]["profile"]
        food_rule = REAL_RULES["food_processing"]["rules"][0]
        result = evaluate_eligibility(profile, [food_rule])
        assert result.status == "likely_match"

    def test_loan_schemes_eligible(self):
        profile = QA_PROFILES["profile_05_aspiring_food_entrepreneur"]["profile"]
        mudra_rule = REAL_RULES["mudra_loan"]["rules"][0]
        result = evaluate_eligibility(profile, [mudra_rule])
        assert result.status == "likely_match"


class TestProfile06Farmer:
    """Farmer/agriculture, Bihar, 10th education."""

    def test_farming_schemes_eligible(self):
        profile = QA_PROFILES["profile_06_farmer"]["profile"]
        # PM-KISAN: has_business → likely_match
        pmkisan_rule = REAL_RULES["pm_kisan"]["rules"][0]
        result = evaluate_eligibility(profile, [pmkisan_rule])
        assert result.status == "likely_match"

        # PMFBY: has_business → likely_match
        pmfby_rule = REAL_RULES["pmfby"]["rules"][0]
        result = evaluate_eligibility(profile, [pmfby_rule])
        assert result.status == "likely_match"

    def test_exams_limited_by_education(self):
        profile = QA_PROFILES["profile_06_farmer"]["profile"]
        exam_rules = get_rules_by_category("exams")
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in exam_rules}

        # Most exams require graduate/postgraduate → 10th education → education fails
        for rule_id, result in results.items():
            assert result.status != "likely_match", f"{rule_id} should not be likely_match for 10th education"

        # RRB Group D accepts 10th → should potentially match (if age allows)
        # Age 40, max 33 → age also fails
        assert results["rrb_group_d"].status == "not_matched"


class TestProfile07WomanEntrepreneur:
    """27-year-old woman, Karnataka, SC category, interested in business + schemes."""

    def test_stand_up_india_eligible(self):
        profile = QA_PROFILES["profile_07_woman_entrepreneur"]["profile"]
        stand_up_rule = REAL_RULES["stand_up_india"]["rules"][0]
        result = evaluate_eligibility(profile, [stand_up_rule])
        assert result.status == "likely_match"

    def test_business_schemes_eligible(self):
        profile = QA_PROFILES["profile_07_woman_entrepreneur"]["profile"]
        # Mudra Loan: age >= 18 → likely_match
        mudra_rule = REAL_RULES["mudra_loan"]["rules"][0]
        result = evaluate_eligibility(profile, [mudra_rule])
        assert result.status == "likely_match"


class TestProfile08MissingAge:
    """Incomplete profile with missing age, Punjab, graduate."""

    def test_insufficient_info_for_age_rules(self):
        profile = QA_PROFILES["profile_08_missing_age"]["profile"]
        exam_rules = get_rules_by_category("exams")
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in exam_rules}

        # Age is unknown → rules requiring age should be insufficient_information
        for rule_id, result in results.items():
            assert result.status in ("insufficient_information", "potential_match"), (
                f"{rule_id}: missing age should not be not_matched or likely_match, got {result.status}"
            )

    def test_education_still_evaluated(self):
        profile = QA_PROFILES["profile_08_missing_age"]["profile"]
        # Education is provided (graduate), so education rules should pass
        ssc_rule = REAL_RULES["ssc_cgl"]["rules"][0]
        result = evaluate_eligibility(profile, [ssc_rule])
        # Education check should pass, but age is unknown → potential_match
        assert result.status == "potential_match"
        # Check that education condition passed
        for cr in result.reasons:
            if cr["field"] == "education_level":
                assert cr["passed"] is True


class TestProfile09MissingState:
    """Incomplete profile with missing state, graduate, age 25."""

    def test_insufficient_info_for_state_rules(self):
        profile = QA_PROFILES["profile_09_missing_state"]["profile"]
        # Rules that require state would get insufficient_information
        # But exam rules don't require state, so they should evaluate normally
        exam_rules = get_rules_by_category("exams")
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in exam_rules}

        # Age 25 + graduate → should be likely_match for exams that accept graduate
        assert results["ssc_cgl"].status == "likely_match"
        assert results["ibps_po"].status == "likely_match"

    def test_age_still_evaluated(self):
        profile = QA_PROFILES["profile_09_missing_state"]["profile"]
        ssc_rule = REAL_RULES["ssc_cgl"]["rules"][0]
        result = evaluate_eligibility(profile, [ssc_rule])
        assert result.status == "likely_match"
        # Age condition should pass
        for cr in result.reasons:
            if cr["field"] == "age":
                assert cr["passed"] is True


class TestProfile10OverAgeLimit:
    """Profile that should clearly fail age requirement (age 45)."""

    def test_all_exams_fail_age(self):
        profile = QA_PROFILES["profile_10_over_age_limit"]["profile"]
        exam_rules = get_rules_by_category("exams")
        results = {rule["id"]: evaluate_eligibility(profile, [rule]) for rule in exam_rules}

        # Age 45 exceeds all exam max ages (28-33)
        for rule_id, result in results.items():
            assert result.status == "not_matched", (
                f"{rule_id}: age 45 should fail, got {result.status}"
            )

    def test_specific_rule_failures(self):
        profile = QA_PROFILES["profile_10_over_age_limit"]["profile"]

        # SSC CGL: max 32 → age 45 > 32
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == "not_matched"
        assert len(result.failed_requirements) > 0
        # Check that age is the failed field
        age_failures = [f for f in result.failed_requirements if f["field"] == "age"]
        assert len(age_failures) > 0

        # IBPS Clerk: max 28 → age 45 > 28
        result = evaluate_eligibility(profile, [REAL_RULES["ibps_clerk"]["rules"][0]])
        assert result.status == "not_matched"

    def test_schemes_still_eligible(self):
        profile = QA_PROFILES["profile_10_over_age_limit"]["profile"]
        # Mudra Loan: only requires age >= 18 → should be likely_match
        mudra_rule = REAL_RULES["mudra_loan"]["rules"][0]
        result = evaluate_eligibility(profile, [mudra_rule])
        assert result.status == "likely_match"


# ═══════════════════════════════════════════════════════
# EDGE CASE TESTS
# ═══════════════════════════════════════════════════════

def _make_dob(years_ago: int) -> str:
    """Generate a DOB string that ensures age is exactly `years_ago`."""
    today = date.today()
    return date(today.year - years_ago, today.month, min(today.day, 28)).isoformat()


class TestEdgeCaseAgeBoundaries:
    """Test exact boundary ages for all rules."""

    def test_exactly_min_age(self):
        """Profile with age exactly at minimum."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(18),
            "education_level": "graduate",
        }
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == "likely_match"

    def test_one_below_min_age(self):
        """Profile with age one year below minimum."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(17),
            "education_level": "graduate",
        }
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == "not_matched"

    def test_exactly_max_age(self):
        """Profile with age exactly at maximum."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(32),
            "education_level": "graduate",
        }
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == "likely_match"

    def test_one_above_max_age(self):
        """Profile with age one year above maximum."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(33),
            "education_level": "graduate",
        }
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == "not_matched"


class TestEdgeCaseMissingFields:
    """Test profiles with various missing fields."""

    def test_empty_profile(self):
        """Profile with no fields at all."""
        profile = {"interests": ["exams"]}
        for rule_id, opp in REAL_RULES.items():
            result = evaluate_eligibility(profile, opp["rules"])
            # All rules should be insufficient_information (missing critical fields)
            assert result.status in ("insufficient_information", "potential_match"), (
                f"{rule_id}: empty profile should not be likely_match"
            )

    def test_missing_education(self):
        """Profile with no education level — age passes, education unknown → potential_match."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(25),
        }
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == "potential_match"

    def test_missing_category(self):
        """Profile with no category — should not affect exam eligibility."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(25),
            "education_level": "graduate",
        }
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == "likely_match"


class TestEdgeCaseCategoryRules:
    """Test category-based rules (Stand-Up India)."""

    def test_sc_eligible(self):
        profile = {"interests": ["schemes"], "category": "sc"}
        result = evaluate_eligibility(profile, [REAL_RULES["stand_up_india"]["rules"][0]])
        assert result.status == "likely_match"

    def test_st_eligible(self):
        profile = {"interests": ["schemes"], "category": "st"}
        result = evaluate_eligibility(profile, [REAL_RULES["stand_up_india"]["rules"][0]])
        assert result.status == "likely_match"

    def test_general_not_eligible(self):
        profile = {"interests": ["schemes"], "category": "general"}
        result = evaluate_eligibility(profile, [REAL_RULES["stand_up_india"]["rules"][0]])
        assert result.status == "not_matched"

    def test_obc_not_eligible(self):
        profile = {"interests": ["schemes"], "category": "obc"}
        result = evaluate_eligibility(profile, [REAL_RULES["stand_up_india"]["rules"][0]])
        assert result.status == "not_matched"


class TestEdgeCaseBooleanRules:
    """Test boolean rules (PM-KISAN, PMFBY)."""

    def test_has_business_true(self):
        profile = {"interests": ["schemes"], "has_business": True}
        result = evaluate_eligibility(profile, [REAL_RULES["pm_kisan"]["rules"][0]])
        assert result.status == "likely_match"

    def test_has_business_false(self):
        profile = {"interests": ["schemes"], "has_business": False}
        result = evaluate_eligibility(profile, [REAL_RULES["pm_kisan"]["rules"][0]])
        assert result.status == "not_matched"

    def test_has_business_missing(self):
        profile = {"interests": ["schemes"]}
        result = evaluate_eligibility(profile, [REAL_RULES["pm_kisan"]["rules"][0]])
        assert result.status == "insufficient_information"


class TestEdgeCaseEducationLevels:
    """Test various education levels against rules."""

    @pytest.mark.parametrize("level,expected_status", [
        ("10th", "not_matched"),       # SSC CGL requires graduate+
        ("12th", "not_matched"),       # SSC CGL requires graduate+
        ("undergraduate", "not_matched"),  # SSC CGL requires graduate+
        ("graduate", "likely_match"),
        ("postgraduate", "likely_match"),
        ("doctorate", "likely_match"),
    ])
    def test_ssc_cgl_education(self, level, expected_status):
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(25),
            "education_level": level,
        }
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.status == expected_status

    @pytest.mark.parametrize("level,expected_status", [
        ("10th", "not_matched"),
        ("12th", "likely_match"),      # RRB NTPC accepts 12th
        ("undergraduate", "not_matched"),
        ("graduate", "likely_match"),
        ("postgraduate", "likely_match"),
    ])
    def test_rrb_ntpc_education(self, level, expected_status):
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(25),
            "education_level": level,
        }
        result = evaluate_eligibility(profile, [REAL_RULES["rrb_ntpc"]["rules"][0]])
        assert result.status == expected_status

    @pytest.mark.parametrize("level,expected_status", [
        ("10th", "likely_match"),      # RRB Group D accepts 10th
        ("12th", "likely_match"),      # RRB Group D accepts 12th
        ("undergraduate", "not_matched"),
        ("graduate", "not_matched"),
    ])
    def test_rrb_group_d_education(self, level, expected_status):
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(25),
            "education_level": level,
        }
        result = evaluate_eligibility(profile, [REAL_RULES["rrb_group_d"]["rules"][0]])
        assert result.status == expected_status


class TestEdgeCaseDuplicateProfile:
    """Test that the same profile produces consistent results."""

    def test_consistent_results(self):
        profile = {
            "interests": ["exams", "business"],
            "date_of_birth": "2000-01-01",
            "state": "Punjab",
            "education_level": "graduate",
            "category": "general",
            "has_business": True,
            "business_stage": "operating",
            "business_industries": ["food"],
        }

        all_rules = get_all_rules()
        results1 = {r["id"]: evaluate_eligibility(profile, [r]) for r in all_rules}
        results2 = {r["id"]: evaluate_eligibility(profile, [r]) for r in all_rules}

        for rule_id in results1:
            assert results1[rule_id].status == results2[rule_id].status, (
                f"{rule_id}: inconsistent results"
            )


# ═══════════════════════════════════════════════════════
# API CONTRACT TESTS (mock-free, eligibility engine only)
# ═══════════════════════════════════════════════════════

class TestEligibilityEngineContract:
    """Verify eligibility engine produces expected data shapes."""

    def test_result_has_all_fields(self):
        profile = QA_PROFILES["profile_02_bcom_graduate"]["profile"]
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])

        assert hasattr(result, "status")
        assert hasattr(result, "matched")
        assert hasattr(result, "confidence")
        assert hasattr(result, "reasons")
        assert hasattr(result, "failed_requirements")
        assert hasattr(result, "unknown_requirements")
        assert hasattr(result, "explanation")

    def test_status_values(self):
        """All possible status values are valid."""
        valid_statuses = {"likely_match", "potential_match", "not_matched", "insufficient_information"}
        for opp in REAL_RULES.values():
            for rule in opp["rules"]:
                profile = {"interests": []}
                result = evaluate_eligibility(profile, [rule])
                assert result.status in valid_statuses

    def test_matched_boolean_consistency(self):
        """matched=True only for likely_match or potential_match."""
        profile = QA_PROFILES["profile_02_bcom_graduate"]["profile"]
        all_rules = get_all_rules()
        for rule in all_rules:
            result = evaluate_eligibility(profile, [rule])
            if result.matched:
                assert result.status in ("likely_match", "potential_match")
            else:
                assert result.status in ("not_matched", "insufficient_information")

    def test_confidence_values(self):
        valid_confidences = {"high", "medium", "low"}
        profile = QA_PROFILES["profile_02_bcom_graduate"]["profile"]
        all_rules = get_all_rules()
        for rule in all_rules:
            result = evaluate_eligibility(profile, [rule])
            assert result.confidence in valid_confidences

    def test_explanation_not_empty(self):
        profile = QA_PROFILES["profile_02_bcom_graduate"]["profile"]
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert len(result.explanation) > 0
        assert "estimate" in result.explanation.lower() or "verify" in result.explanation.lower()


class TestGetProfileValue:
    """Test the get_profile_value helper."""

    def test_age_from_dob(self):
        dob = _make_dob(25)
        age, present = get_profile_value({"date_of_birth": dob}, "age")
        assert present is True
        assert age == 25

    def test_age_missing_dob(self):
        age, present = get_profile_value({}, "age")
        assert present is False
        assert age is None

    def test_regular_field(self):
        val, present = get_profile_value({"state": "Punjab"}, "state")
        assert present is True
        assert val == "Punjab"

    def test_missing_field(self):
        val, present = get_profile_value({}, "state")
        assert present is False
        assert val is None


class TestEvaluateCondition:
    """Test individual condition evaluation."""

    def test_gte_pass(self):
        cond = {"field": "age", "operator": "gte", "value": 18, "value_type": "number"}
        profile = {"date_of_birth": _make_dob(25)}
        result = evaluate_condition(profile, cond)
        assert result.passed is True
        assert result.unknown is False

    def test_gte_fail(self):
        cond = {"field": "age", "operator": "gte", "value": 18, "value_type": "number"}
        profile = {"date_of_birth": _make_dob(15)}
        result = evaluate_condition(profile, cond)
        assert result.passed is False
        assert result.unknown is False

    def test_in_pass(self):
        cond = {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"}
        result = evaluate_condition({"education_level": "graduate"}, cond)
        assert result.passed is True

    def test_in_fail(self):
        cond = {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"}
        result = evaluate_condition({"education_level": "10th"}, cond)
        assert result.passed is False

    def test_unknown_operator(self):
        cond = {"field": "age", "operator": "UNKNOWN", "value": 18, "value_type": "number"}
        result = evaluate_condition({"date_of_birth": "2000-01-01"}, cond)
        assert result.unknown is True

    def test_missing_field_returns_unknown(self):
        cond = {"field": "state", "operator": "eq", "value": "Punjab", "value_type": "string"}
        result = evaluate_condition({}, cond)
        assert result.unknown is True
        assert result.passed is False


# ═══════════════════════════════════════════════════════
# HUMAN-SENSE VALIDATION
# These tests verify that results make intuitive sense.
# ═══════════════════════════════════════════════════════

class TestHumanSenseValidation:
    """Verify results are logically sensible."""

    def test_young_student_should_match_ssc_ntpc(self):
        """A 21yo graduate should match SSC CGL and RRB NTPC."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(21),
            "education_level": "graduate",
        }
        ssc = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        ntpc = evaluate_eligibility(profile, [REAL_RULES["rrb_ntpc"]["rules"][0]])
        assert ssc.status == "likely_match"
        assert ntpc.status == "likely_match"

    def test_old_person_should_not_match_exams(self):
        """A 45-year-old should not match any exam with max age 28-33."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(45),
            "education_level": "graduate",
        }
        for rule_id, opp in REAL_RULES.items():
            if opp["category"] == "exams":
                result = evaluate_eligibility(profile, opp["rules"])
                assert result.status == "not_matched", f"{rule_id}: 45yo should not match"

    def test_10th_pass_should_not_match_graduate_exams(self):
        """A person with 10th education should not match graduate-level exams."""
        profile = {
            "interests": ["exams"],
            "date_of_birth": _make_dob(25),
            "education_level": "10th",
        }
        graduate_exams = ["ssc_cgl", "ibps_po", "ibps_clerk", "upsc_cse"]
        for exam_id in graduate_exams:
            result = evaluate_eligibility(profile, [REAL_RULES[exam_id]["rules"][0]])
            assert result.status == "not_matched", f"{exam_id}: 10th should not match"

    def test_sc_category_matches_stand_up_india(self):
        """SC category person should match Stand-Up India."""
        profile = {"interests": ["schemes"], "category": "sc"}
        result = evaluate_eligibility(profile, [REAL_RULES["stand_up_india"]["rules"][0]])
        assert result.status == "likely_match"

    def test_general_category_should_not_match_stand_up_india(self):
        """General category person should not match Stand-Up India."""
        profile = {"interests": ["schemes"], "category": "general"}
        result = evaluate_eligibility(profile, [REAL_RULES["stand_up_india"]["rules"][0]])
        assert result.status == "not_matched"

    def test_business_owner_matches_mudra(self):
        """A business owner age 18+ should match Mudra Loan."""
        profile = {
            "interests": ["schemes"],
            "date_of_birth": _make_dob(30),
            "has_business": True,
        }
        result = evaluate_eligibility(profile, [REAL_RULES["mudra_loan"]["rules"][0]])
        assert result.status == "likely_match"

    def test_food_entrepreneur_matches_food_processing(self):
        """A person interested in food business should match food processing."""
        profile = {
            "interests": ["business"],
            "date_of_birth": _make_dob(25),
        }
        result = evaluate_eligibility(profile, [REAL_RULES["food_processing"]["rules"][0]])
        assert result.status == "likely_match"

    def test_not_matched_results_hidden(self):
        """not_matched results should have matched=False."""
        profile = QA_PROFILES["profile_10_over_age_limit"]["profile"]
        result = evaluate_eligibility(profile, [REAL_RULES["ssc_cgl"]["rules"][0]])
        assert result.matched is False
        assert result.status == "not_matched"


# ═══════════════════════════════════════════════════════
# RULES DATA INTEGRITY
# ═══════════════════════════════════════════════════════

class TestRulesDataIntegrity:
    """Verify the QA rules data is well-formed."""

    def test_all_rules_have_required_fields(self):
        for rule_id, opp in REAL_RULES.items():
            assert "name" in opp, f"{rule_id} missing name"
            assert "category" in opp, f"{rule_id} missing category"
            assert "rules" in opp, f"{rule_id} missing rules"
            assert len(opp["rules"]) > 0, f"{rule_id} has no rules"
            for rule in opp["rules"]:
                assert "id" in rule, f"{rule_id} rule missing id"
                assert "logic" in rule, f"{rule_id} rule missing logic"
                assert "conditions" in rule, f"{rule_id} rule missing conditions"
                assert rule["logic"] in ("AND", "OR"), f"{rule_id} invalid logic: {rule['logic']}"
                for cond in rule["conditions"]:
                    assert "field" in cond, f"{rule_id} condition missing field"
                    assert "operator" in cond, f"{rule_id} condition missing operator"
                    assert "value" in cond, f"{rule_id} condition missing value"

    def test_get_all_rules_count(self):
        all_rules = get_all_rules()
        assert len(all_rules) == len(REAL_RULES)

    def test_get_rules_by_category(self):
        exam_rules = get_rules_by_category("exams")
        scheme_rules = get_rules_by_category("schemes")
        business_rules = get_rules_by_category("business")

        assert len(exam_rules) > 0
        assert len(scheme_rules) > 0
        assert len(business_rules) > 0

        for r in exam_rules:
            assert r["opportunity_category"] == "exams"
        for r in scheme_rules:
            assert r["opportunity_category"] == "schemes"
        for r in business_rules:
            assert r["opportunity_category"] == "business"

    def test_qa_profiles_count(self):
        assert len(QA_PROFILES) == 10

    def test_qa_profiles_have_expected_behavior(self):
        for profile_id, profile_data in QA_PROFILES.items():
            assert "description" in profile_data, f"{profile_id} missing description"
            assert "profile" in profile_data, f"{profile_id} missing profile"
            assert "expected_behavior" in profile_data, f"{profile_id} missing expected_behavior"
            assert "interests" in profile_data["profile"], f"{profile_id} profile missing interests"
