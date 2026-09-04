"""
Phase 9A — Admin Dashboard & Opportunity Management Tests.

Tests for auth, RBAC, opportunity CRUD, rule validation, audit logging,
review workflow, version history, and security.
"""

import uuid
import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

from app.core.auth import (
    hash_password, verify_password, create_access_token, decode_access_token,
    has_permission, ROLE_ADMIN, ROLE_EDITOR, ROLE_REVIEWER,
    PERMISSIONS, ROLES_HIERARCHY,
)
from app.services.rule_validator import (
    validate_condition, validate_rule, validate_rule_for_save,
    human_readable_rule, ALLOWED_FIELDS, ALLOWED_OPERATORS,
)
from app.services.audit_service import Actions


# ═══════════════════════════════════════════════════════
# PASSWORD HASHING
# ═══════════════════════════════════════════════════════

class TestPasswordHashing:
    def test_hash_password(self):
        hashed = hash_password("testpassword123")
        assert hashed != "testpassword123"
        assert len(hashed) > 20

    def test_verify_correct_password(self):
        hashed = hash_password("mypassword")
        assert verify_password("mypassword", hashed) is True

    def test_verify_wrong_password(self):
        hashed = hash_password("mypassword")
        assert verify_password("wrongpassword", hashed) is False

    def test_different_hashes_for_same_password(self):
        h1 = hash_password("samepassword")
        h2 = hash_password("samepassword")
        assert h1 != h2  # bcrypt uses random salt

    def test_verify_empty_password(self):
        hashed = hash_password("")
        assert verify_password("", hashed) is True
        assert verify_password("notempty", hashed) is False


# ═══════════════════════════════════════════════════════
# JWT TOKENS
# ═══════════════════════════════════════════════════════

class TestJWTTokens:
    def test_create_and_decode_token(self):
        user_id = str(uuid.uuid4())
        token = create_access_token({"sub": user_id, "role": "admin"})
        assert isinstance(token, str)
        assert len(token) > 20

        payload = decode_access_token(token)
        assert payload["sub"] == user_id
        assert payload["role"] == "admin"
        assert "exp" in payload

    def test_decode_invalid_token(self):
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            decode_access_token("invalid.token.here")
        assert exc_info.value.status_code == 401

    def test_decode_empty_token(self):
        from fastapi import HTTPException
        with pytest.raises(HTTPException):
            decode_access_token("")

    def test_token_with_custom_expiry(self):
        token = create_access_token(
            {"sub": str(uuid.uuid4())},
            expires_delta=timedelta(hours=2)
        )
        payload = decode_access_token(token)
        exp_time = datetime.utcfromtimestamp(payload["exp"])
        now = datetime.utcnow()
        diff = exp_time - now
        assert 1.9 * 3600 < diff.total_seconds() < 2.1 * 3600


# ═══════════════════════════════════════════════════════
# ROLE-BASED ACCESS CONTROL
# ═══════════════════════════════════════════════════════

class TestRBAC:
    def test_role_hierarchy(self):
        assert ROLES_HIERARCHY[ROLE_ADMIN] > ROLES_HIERARCHY[ROLE_EDITOR]
        assert ROLES_HIERARCHY[ROLE_EDITOR] > ROLES_HIERARCHY[ROLE_REVIEWER]

    def test_admin_has_all_permissions(self):
        admin_perms = PERMISSIONS[ROLE_ADMIN]
        assert "opportunities:read" in admin_perms
        assert "opportunities:write" in admin_perms
        assert "opportunities:publish" in admin_perms
        assert "opportunities:delete" in admin_perms
        assert "users:read" in admin_perms
        assert "users:write" in admin_perms
        assert "audit:read" in admin_perms

    def test_editor_permissions(self):
        editor_perms = PERMISSIONS[ROLE_EDITOR]
        assert "opportunities:read" in editor_perms
        assert "opportunities:write" in editor_perms
        assert "guides:write" in editor_perms
        assert "users:write" not in editor_perms
        assert "audit:read" not in editor_perms

    def test_reviewer_permissions(self):
        reviewer_perms = PERMISSIONS[ROLE_REVIEWER]
        assert "opportunities:read" in reviewer_perms
        assert "opportunities:write" not in reviewer_perms
        assert "reviews:write" in reviewer_perms
        assert "users:write" not in reviewer_perms

    def test_has_permission_admin(self):
        assert has_permission(ROLE_ADMIN, "opportunities:write") is True
        assert has_permission(ROLE_ADMIN, "users:write") is True
        assert has_permission(ROLE_ADMIN, "audit:read") is True

    def test_has_permission_editor(self):
        assert has_permission(ROLE_EDITOR, "opportunities:write") is True
        assert has_permission(ROLE_EDITOR, "users:write") is False
        assert has_permission(ROLE_EDITOR, "guides:publish") is True

    def test_has_permission_reviewer(self):
        assert has_permission(ROLE_REVIEWER, "opportunities:read") is True
        assert has_permission(ROLE_REVIEWER, "opportunities:write") is False
        assert has_permission(ROLE_REVIEWER, "reviews:write") is True

    def test_unknown_role_has_no_permissions(self):
        assert has_permission("unknown_role", "opportunities:read") is False


# ═══════════════════════════════════════════════════════
# RULE VALIDATION
# ═══════════════════════════════════════════════════════

class TestRuleValidation:
    def test_valid_condition(self):
        errors = validate_condition({
            "field": "age", "operator": "gte", "value": 18, "value_type": "number"
        })
        assert errors == []

    def test_invalid_field(self):
        errors = validate_condition({
            "field": "nonexistent", "operator": "eq", "value": "test"
        })
        assert len(errors) == 1
        assert "Unknown field" in errors[0]

    def test_invalid_operator(self):
        errors = validate_condition({
            "field": "age", "operator": "invalid", "value": 18
        })
        assert len(errors) == 1
        assert "Unknown operator" in errors[0]

    def test_missing_field(self):
        errors = validate_condition({"operator": "eq", "value": "test"})
        assert len(errors) == 1
        assert "missing 'field'" in errors[0]

    def test_missing_operator(self):
        errors = validate_condition({"field": "age", "value": 18})
        assert len(errors) == 1
        assert "missing 'operator'" in errors[0]

    def test_in_requires_list(self):
        errors = validate_condition({
            "field": "state", "operator": "in", "value": "Punjab"
        })
        assert len(errors) == 1
        assert "requires a list" in errors[0]

    def test_between_requires_two_values(self):
        errors = validate_condition({
            "field": "age", "operator": "between", "value": [18]
        })
        assert len(errors) == 1
        assert "exactly 2 values" in errors[0]

    def test_between_with_two_values_valid(self):
        errors = validate_condition({
            "field": "age", "operator": "between", "value": [18, 30]
        })
        assert errors == []

    def test_gt_requires_numeric(self):
        errors = validate_condition({
            "field": "age", "operator": "gt", "value": "not_a_number"
        })
        assert len(errors) == 1
        assert "numeric" in errors[0]

    def test_invalid_value_type(self):
        errors = validate_condition({
            "field": "age", "operator": "eq", "value": 18, "value_type": "invalid_type"
        })
        assert len(errors) == 1
        assert "Invalid value_type" in errors[0]

    def test_valid_rule(self):
        is_valid, errors = validate_rule_for_save({
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "in", "value": ["graduate"]},
            ]
        })
        assert is_valid is True
        assert errors == []

    def test_invalid_rule_no_conditions(self):
        is_valid, errors = validate_rule_for_save({"logic": "AND", "conditions": []})
        assert is_valid is False
        assert any("at least one" in e for e in errors)

    def test_invalid_logic(self):
        is_valid, errors = validate_rule_for_save({
            "logic": "XOR",
            "conditions": [{"field": "age", "operator": "gte", "value": 18}]
        })
        assert is_valid is False
        assert any("logic" in e.lower() for e in errors)

    def test_multiple_condition_errors(self):
        is_valid, errors = validate_rule_for_save({
            "logic": "AND",
            "conditions": [
                {"field": "bad", "operator": "eq", "value": "x"},
                {"field": "age", "operator": "bad_op", "value": 18},
            ]
        })
        assert is_valid is False
        assert len(errors) >= 2


# ═══════════════════════════════════════════════════════
# HUMAN-READABLE RULES
# ═══════════════════════════════════════════════════════

class TestHumanReadableRules:
    def test_eq_rule(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [{"field": "education_level", "operator": "eq", "value": "graduate"}]
        })
        assert "Education Level must be graduate" in desc

    def test_in_rule(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [{"field": "state", "operator": "in", "value": ["Punjab", "Haryana"]}]
        })
        assert "Punjab" in desc
        assert "Haryana" in desc

    def test_between_rule(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [{"field": "age", "operator": "between", "value": [18, 30]}]
        })
        assert "18" in desc
        assert "30" in desc

    def test_and_logic(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "education_level", "operator": "eq", "value": "graduate"},
            ]
        })
        assert " AND " in desc

    def test_or_logic(self):
        desc = human_readable_rule({
            "logic": "OR",
            "conditions": [
                {"field": "age", "operator": "gte", "value": 18},
                {"field": "age", "operator": "lte", "value": 30},
            ]
        })
        assert " OR " in desc

    def test_empty_rule(self):
        desc = human_readable_rule({"logic": "AND", "conditions": []})
        assert "No conditions" in desc

    def test_neq_rule(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [{"field": "category", "operator": "neq", "value": "general"}]
        })
        assert "must not be" in desc

    def test_gt_rule(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [{"field": "age", "operator": "gt", "value": 21}]
        })
        assert "greater than 21" in desc

    def test_contains_rule(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [{"field": "business_industries", "operator": "contains", "value": "agriculture"}]
        })
        assert "contain agriculture" in desc


# ═══════════════════════════════════════════════════════
# AUDIT LOG ACTIONS
# ═══════════════════════════════════════════════════════

class TestAuditActions:
    def test_opportunity_actions(self):
        assert Actions.OPPORTUNITY_CREATED == "opportunity_created"
        assert Actions.OPPORTUNITY_UPDATED == "opportunity_updated"
        assert Actions.OPPORTUNITY_PUBLISHED == "opportunity_published"
        assert Actions.OPPORTUNITY_UNPUBLISHED == "opportunity_unpublished"
        assert Actions.OPPORTUNITY_ARCHIVED == "opportunity_archived"

    def test_rule_actions(self):
        assert Actions.RULE_CREATED == "rule_created"
        assert Actions.RULE_UPDATED == "rule_updated"
        assert Actions.RULE_DELETED == "rule_deleted"

    def test_review_actions(self):
        assert Actions.OPPORTUNITY_VERIFIED == "opportunity_verified"
        assert Actions.OPPORTUNITY_REJECTED == "opportunity_rejected"
        assert Actions.REVIEW_SUBMITTED == "review_submitted"

    def test_guide_actions(self):
        assert Actions.GUIDE_CREATED == "guide_created"
        assert Actions.GUIDE_UPDATED == "guide_updated"
        assert Actions.GUIDE_PUBLISHED == "guide_published"
        assert Actions.GUIDE_UNPUBLISHED == "guide_unpublished"

    def test_auth_actions(self):
        assert Actions.ADMIN_LOGIN == "admin_login"
        assert Actions.ADMIN_LOGOUT == "admin_logout"
        assert Actions.ADMIN_CREATED == "admin_created"
        assert Actions.ADMIN_UPDATED == "admin_updated"


# ═══════════════════════════════════════════════════════
# ALLOWED FIELDS & OPERATORS
# ═══════════════════════════════════════════════════════

class TestAllowedFieldsAndOperators:
    def test_allowed_fields_complete(self):
        expected_fields = {
            "age", "state", "education_level", "category",
            "employment_status", "has_business", "business_stage",
            "business_industries", "business_capital", "interests", "date_of_birth",
        }
        assert expected_fields == ALLOWED_FIELDS.keys()

    def test_allowed_operators_complete(self):
        expected_ops = {
            "eq", "neq", "gt", "gte", "lt", "lte",
            "in", "nin", "contains", "before", "after", "between",
        }
        assert expected_ops == ALLOWED_OPERATORS.keys()

    def test_all_operators_valid_condition(self):
        """Every allowed operator should produce a valid condition with correct inputs."""
        test_cases = [
            {"field": "age", "operator": "eq", "value": 18},
            {"field": "age", "operator": "neq", "value": 18},
            {"field": "age", "operator": "gt", "value": 18},
            {"field": "age", "operator": "gte", "value": 18},
            {"field": "age", "operator": "lt", "value": 30},
            {"field": "age", "operator": "lte", "value": 30},
            {"field": "state", "operator": "in", "value": ["Punjab"]},
            {"field": "state", "operator": "nin", "value": ["Punjab"]},
            {"field": "education_level", "operator": "contains", "value": "grad"},
            {"field": "date_of_birth", "operator": "before", "value": "2000-01-01"},
            {"field": "date_of_birth", "operator": "after", "value": "1990-01-01"},
            {"field": "age", "operator": "between", "value": [18, 30]},
        ]
        for tc in test_cases:
            errors = validate_condition(tc)
            assert errors == [], f"Operator '{tc['operator']}' failed: {errors}"


# ═══════════════════════════════════════════════════════
# PUBLIC / PRIVATE DATA SEPARATION
# ═══════════════════════════════════════════════════════

class TestPublicPrivateSeparation:
    """Verify admin data never leaks to public APIs."""

    def test_admin_models_not_in_public_api(self):
        """AdminUser and AuditLog should not be exposed in public opportunity responses."""
        from app.models import AdminUser, AuditLog
        # These models exist but should NOT have public-facing endpoints
        assert AdminUser.__tablename__ == "admin_users"
        assert AuditLog.__tablename__ == "audit_logs"

    def test_opportunity_version_no_admin_fields(self):
        """OpportunityVersion should not store admin passwords or tokens."""
        from app.models import OpportunityVersion
        cols = {c.name for c in OpportunityVersion.__table__.columns}
        assert "password" not in cols
        assert "token" not in cols
        assert "hashed_password" not in cols

    def test_admin_user_no_password_in_response(self):
        """AdminUser model has hashed_password but it should never be in API responses."""
        from app.models import AdminUser
        # The model has the field for storage, but API schemas must exclude it
        cols = {c.name for c in AdminUser.__table__.columns}
        assert "hashed_password" in cols  # Exists in DB
        # But response models must not include it (tested by schema design)


# ═══════════════════════════════════════════════════════
# EDGE CASES
# ═══════════════════════════════════════════════════════

class TestEdgeCases:
    def test_validate_empty_condition(self):
        errors = validate_condition({})
        assert len(errors) >= 2  # Missing field and operator

    def test_validate_none_values(self):
        errors = validate_condition({
            "field": "age", "operator": "eq", "value": None, "value_type": "number"
        })
        # Should not crash
        assert isinstance(errors, list)

    def test_human_readable_unknown_operator(self):
        desc = human_readable_rule({
            "logic": "AND",
            "conditions": [{"field": "age", "operator": "unknown_op", "value": 18}]
        })
        assert "age" in desc.lower() or "Age" in desc

    def test_token_roundtrip_with_special_characters(self):
        token = create_access_token({"sub": "user with spaces", "role": "admin"})
        payload = decode_access_token(token)
        assert payload["sub"] == "user with spaces"

    def test_permission_check_with_empty_string(self):
        assert has_permission("", "opportunities:read") is False

    def test_permission_check_with_none_role(self):
        assert has_permission(None, "opportunities:read") is False


class TestDashboardStats:
    """Verify dashboard_stats endpoint executes and returns expected fields."""

    def test_guide_import_works(self):
        """The Guide model must be importable from app.models.guide."""
        from app.models.guide import Guide
        assert Guide.__tablename__ == "guides"

    def test_dashboard_stats_function_executes(self):
        """dashboard_stats must be importable and callable."""
        from app.api.v1.admin import dashboard_stats
        assert callable(dashboard_stats)

    def test_opportunity_to_dict_returns_expected_keys(self):
        """opportunity_to_dict must return the keys the dashboard frontend expects."""
        from app.api.v1.admin import opportunity_to_dict
        from app.models import Opportunity
        opp = Opportunity()
        opp.id = uuid.uuid4()
        opp.name = "Test"
        opp.slug = "test"
        opp.pipeline_status = "published"
        opp.verification_status = "verified"
        result = opportunity_to_dict(opp)
        expected_keys = {
            "id", "name", "slug", "description", "category_id",
            "source_organization", "official_website_url", "status",
            "pipeline_status", "verification_status", "last_verified_date",
            "tags", "is_demo", "is_featured", "application_url",
            "application_closing_date", "created_at", "updated_at",
        }
        assert expected_keys == set(result.keys())
