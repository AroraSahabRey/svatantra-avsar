"""
Tests for Phase 6: import validation, duplicate detection, search, data quality, expiration.
"""

import pytest
from datetime import date, datetime, timedelta
from uuid import uuid4

from app.services.import_service import (
    validate_opportunity_record,
    normalize_slug,
    detect_duplicates,
    generate_rules_from_record,
)
from app.services.search_service import search_opportunities, search_with_relevance
from app.services.quality_service import get_data_quality_report, flag_expired_opportunities
from app.models import Opportunity, OpportunityCategory, OfficialSource


# ── Import Validation Tests ──


class TestValidateOpportunityRecord:
    """Tests for opportunity record validation."""

    def test_valid_record(self):
        """Valid record passes validation."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_sources": [
                {"label": "Official", "url": "https://example.com", "type": "website"}
            ],
        }
        errors = validate_opportunity_record(record)
        assert errors == []

    def test_missing_name(self):
        """Record without name fails."""
        record = {
            "category": "exams",
            "description": "A test opportunity",
        }
        errors = validate_opportunity_record(record)
        assert "Title/name is required" in errors

    def test_missing_category(self):
        """Record without category fails."""
        record = {
            "name": "Test Opportunity",
            "description": "A test opportunity",
        }
        errors = validate_opportunity_record(record)
        assert "Category is required" in errors

    def test_invalid_category(self):
        """Record with invalid category fails."""
        record = {
            "name": "Test Opportunity",
            "category": "invalid",
            "description": "A test opportunity",
        }
        errors = validate_opportunity_record(record)
        assert any("Invalid category" in e for e in errors)

    def test_missing_description(self):
        """Record without description fails."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
        }
        errors = validate_opportunity_record(record)
        assert "Description is required" in errors

    def test_no_source_url(self):
        """Record without any source URL fails."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
        }
        errors = validate_opportunity_record(record)
        assert any("official source URL is required" in e for e in errors)

    def test_empty_source_url(self):
        """Record with empty source URL fails."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_sources": [{"label": "Official", "url": ""}],
        }
        errors = validate_opportunity_record(record)
        assert any("Source URL cannot be empty" in e for e in errors)

    def test_invalid_source_url(self):
        """Record with invalid source URL fails."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_sources": [{"label": "Official", "url": "not-a-url"}],
        }
        errors = validate_opportunity_record(record)
        assert any("Invalid source URL" in e for e in errors)

    def test_valid_official_website_url(self):
        """Record with official_website_url passes."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_website_url": "https://example.com",
        }
        errors = validate_opportunity_record(record)
        assert errors == []

    def test_invalid_date_format(self):
        """Record with invalid date format fails."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_website_url": "https://example.com",
            "application_closing_date": "not-a-date",
        }
        errors = validate_opportunity_record(record)
        assert any("Invalid date format" in e for e in errors)

    def test_valid_date_format(self):
        """Record with valid date format passes."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_website_url": "https://example.com",
            "application_closing_date": "2026-12-31",
        }
        errors = validate_opportunity_record(record)
        assert errors == []

    def test_invalid_eligibility_rule(self):
        """Record with invalid eligibility rule fails."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_website_url": "https://example.com",
            "eligibility_rules": ["not-a-dict"],
        }
        errors = validate_opportunity_record(record)
        assert any("Eligibility rule must be a dictionary" in e for e in errors)

    def test_eligibility_rule_no_conditions(self):
        """Record with eligibility rule without conditions fails."""
        record = {
            "name": "Test Opportunity",
            "category": "exams",
            "description": "A test opportunity",
            "official_website_url": "https://example.com",
            "eligibility_rules": [{"conditions": []}],
        }
        errors = validate_opportunity_record(record)
        assert any("must have at least one condition" in e for e in errors)


# ── Normalize Slug Tests ──


class TestNormalizeSlug:
    """Tests for slug normalization."""

    def test_basic_slug(self):
        """Basic slug generation."""
        assert normalize_slug("Test Opportunity") == "test-opportunity"

    def test_special_characters(self):
        """Special characters are removed."""
        assert normalize_slug("UPSC Civil Services Exam 2026!") == "upsc-civil-services-exam-2026"

    def test_multiple_spaces(self):
        """Multiple spaces are collapsed."""
        assert normalize_slug("Test   Opportunity") == "test-opportunity"

    def test_leading_trailing_spaces(self):
        """Leading/trailing spaces are trimmed."""
        assert normalize_slug("  Test Opportunity  ") == "test-opportunity"

    def test_underscores(self):
        """Underscores are converted to hyphens."""
        assert normalize_slug("test_opportunity") == "test-opportunity"


# ── Generate Rules Tests ──


class TestGenerateRulesFromRecord:
    """Tests for rule generation from records."""

    def test_age_rules(self):
        """Age rules are generated correctly."""
        record = {"min_age": 18, "max_age": 32}
        rules = generate_rules_from_record(record)
        assert len(rules) == 1
        conditions = rules[0]["conditions"]
        assert len(conditions) == 2
        assert conditions[0]["field"] == "age"
        assert conditions[0]["operator"] == "gte"
        assert conditions[0]["value"] == 18
        assert conditions[1]["field"] == "age"
        assert conditions[1]["operator"] == "lte"
        assert conditions[1]["value"] == 32

    def test_education_rules(self):
        """Education rules are generated correctly."""
        record = {"education_levels": ["graduate", "postgraduate"]}
        rules = generate_rules_from_record(record)
        assert len(rules) == 1
        conditions = rules[0]["conditions"]
        assert len(conditions) == 1
        assert conditions[0]["field"] == "education_level"
        assert conditions[0]["operator"] == "in"
        assert conditions[0]["value"] == ["graduate", "postgraduate"]

    def test_state_rules(self):
        """State rules are generated correctly."""
        record = {"state_availability": ["Maharashtra", "Karnataka"]}
        rules = generate_rules_from_record(record)
        assert len(rules) == 1
        conditions = rules[0]["conditions"]
        assert len(conditions) == 1
        assert conditions[0]["field"] == "state"
        assert conditions[0]["operator"] == "in"
        assert conditions[0]["value"] == ["Maharashtra", "Karnataka"]

    def test_no_rules(self):
        """No rules generated for empty record."""
        record = {}
        rules = generate_rules_from_record(record)
        assert rules == []

    def test_ambiguous_requirements(self):
        """Ambiguous requirements generate review rule."""
        record = {"has_ambiguous_requirements": True}
        rules = generate_rules_from_record(record)
        assert len(rules) == 1
        conditions = rules[0]["conditions"]
        assert conditions[0]["field"] == "needs_review"
        assert conditions[0]["value"] is True


# ── Duplicate Detection Tests ──


@pytest.mark.asyncio
class TestDetectDuplicates:
    """Tests for duplicate detection."""

    async def test_no_duplicates(self, db_session):
        """No duplicates found for new opportunity."""
        record = {
            "name": "Unique Opportunity",
            "source_organization": "Unique Org",
            "official_sources": [{"url": "https://unique.example.com"}],
        }
        duplicates = await detect_duplicates(db_session, record)
        assert duplicates == []

    async def test_exact_name_match(self, db_session, test_opportunity):
        """Exact name match detected as duplicate."""
        record = {
            "name": test_opportunity.name,
        }
        duplicates = await detect_duplicates(db_session, record)
        assert len(duplicates) == 1
        assert duplicates[0].id == test_opportunity.id

    async def test_same_url_match(self, db_session, test_opportunity):
        """Same URL detected as duplicate."""
        record = {
            "name": "Different Name",
            "official_sources": [{"url": test_opportunity.official_website_url}],
        }
        duplicates = await detect_duplicates(db_session, record)
        assert len(duplicates) == 1
        assert duplicates[0].id == test_opportunity.id


# ── Search Tests ──


@pytest.mark.asyncio
class TestSearchOpportunities:
    """Tests for opportunity search."""

    async def test_search_by_name(self, db_session, test_opportunity):
        """Search finds opportunity by name."""
        opportunities, total = await search_opportunities(
            db_session, "SSC", is_demo=False
        )
        assert total >= 1
        assert any("SSC" in o.name for o in opportunities)

    async def test_search_by_organization(self, db_session, test_opportunity):
        """Search finds opportunity by organization."""
        opportunities, total = await search_opportunities(
            db_session, "Staff Selection", is_demo=False
        )
        assert total >= 1

    async def test_search_no_results(self, db_session):
        """Search returns no results for non-existent term."""
        opportunities, total = await search_opportunities(
            db_session, "XYZNONEXISTENT", is_demo=False
        )
        assert total == 0

    async def test_search_with_category_filter(self, db_session, test_opportunity):
        """Search with category filter."""
        opportunities, total = await search_opportunities(
            db_session, "Exam", category_slug="exams", is_demo=False
        )
        assert total >= 1

    async def test_search_pagination(self, db_session, test_opportunity):
        """Search with pagination."""
        opportunities, total = await search_opportunities(
            db_session, "", is_demo=False, page=1, per_page=1
        )
        assert len(opportunities) <= 1


# ── Quality Service Tests ──


@pytest.mark.asyncio
class TestQualityService:
    """Tests for data quality service."""

    async def test_get_quality_report(self, db_session):
        """Quality report returns metrics."""
        report = await get_data_quality_report(db_session)
        assert "total_opportunities" in report
        assert "demo_opportunities" in report
        assert "real_opportunities" in report
        assert "by_category" in report

    async def test_flag_expired_opportunities(self, db_session, expired_opportunity):
        """Expired opportunities are flagged."""
        count = await flag_expired_opportunities(db_session)
        assert count >= 1


# ── Expiration Tests ──


@pytest.mark.asyncio
class TestExpiration:
    """Tests for opportunity expiration."""

    async def test_expired_opportunity_detected(self, db_session, expired_opportunity):
        """Expired opportunity is detected."""
        today = datetime.utcnow().date()
        assert expired_opportunity.application_closing_date < today
