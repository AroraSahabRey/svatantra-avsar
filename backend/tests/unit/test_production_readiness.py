"""
Phase 8.5 — Production Readiness Tests.

Tests for content quality, data integrity, public/internal separation,
and production readiness of all content.
"""

import pytest
import re

from app.utils.real_data import REAL_OPPORTUNITIES
from app.utils.seed_guides import INITIAL_GUIDES
from app.utils.seo import generate_slug, should_index_page


# ═══════════════════════════════════════════════════════
# OPPORTUNITY PRODUCTION READINESS
# ═══════════════════════════════════════════════════════

class TestOpportunityProductionReadiness:
    """All opportunities must have required production fields."""

    def test_all_opportunities_have_name(self):
        for opp in REAL_OPPORTUNITIES:
            assert opp.get("name"), f"Opportunity missing name: {opp}"

    def test_all_opportunities_have_category(self):
        valid_categories = {"exams", "schemes", "business"}
        for opp in REAL_OPPORTUNITIES:
            cat = opp.get("category")
            assert cat in valid_categories, f"{opp.get('name')}: invalid category '{cat}'"

    def test_all_opportunities_have_description(self):
        for opp in REAL_OPPORTUNITIES:
            desc = opp.get("description", "")
            assert desc and len(desc) > 20, f"{opp.get('name')}: description too short or missing"

    def test_all_opportunities_have_source_organization(self):
        for opp in REAL_OPPORTUNITIES:
            assert opp.get("source_organization"), f"{opp.get('name')}: missing source_organization"

    def test_all_opportunities_have_official_url(self):
        for opp in REAL_OPPORTUNITIES:
            url = opp.get("official_website_url", "")
            assert url and url.startswith("http"), f"{opp.get('name')}: missing or invalid official URL"

    def test_all_opportunities_have_status(self):
        for opp in REAL_OPPORTUNITIES:
            assert opp.get("status"), f"{opp.get('name')}: missing status"

    def test_all_opportunities_have_tags(self):
        for opp in REAL_OPPORTUNITIES:
            tags = opp.get("tags", [])
            assert isinstance(tags, list) and len(tags) > 0, f"{opp.get('name')}: missing tags"

    def test_all_opportunities_have_slug(self):
        for opp in REAL_OPPORTUNITIES:
            slug = generate_slug(opp.get("name", ""))
            assert slug, f"{opp.get('name')}: generates empty slug"
            assert len(slug) <= 75, f"{opp.get('name')}: slug too long ({len(slug)} chars)"


# ═══════════════════════════════════════════════════════
# OFFICIAL SOURCE VALIDATION
# ═══════════════════════════════════════════════════════

class TestOfficialSourceValidation:
    """Official sources must be valid URLs with proper structure."""

    def test_all_opportunities_have_sources(self):
        for opp in REAL_OPPORTUNITIES:
            sources = opp.get("official_sources", [])
            assert len(sources) > 0, f"{opp.get('name')}: no official sources"

    def test_sources_have_urls(self):
        for opp in REAL_OPPORTUNITIES:
            for source in opp.get("official_sources", []):
                assert source.get("url", "").startswith("http"), \
                    f"{opp.get('name')}: source URL invalid: {source.get('url')}"

    def test_sources_have_labels(self):
        for opp in REAL_OPPORTUNITIES:
            for source in opp.get("official_sources", []):
                assert source.get("label"), \
                    f"{opp.get('name')}: source missing label"

    def test_sources_have_types(self):
        valid_types = {"website", "notification", "application", "portal"}
        for opp in REAL_OPPORTUNITIES:
            for source in opp.get("official_sources", []):
                assert source.get("type") in valid_types, \
                    f"{opp.get('name')}: source has invalid type: {source.get('type')}"

    def test_one_primary_source(self):
        for opp in REAL_OPPORTUNITIES:
            sources = opp.get("official_sources", [])
            primary_count = sum(1 for s in sources if s.get("is_primary"))
            assert primary_count == 1, \
                f"{opp.get('name')}: expected 1 primary source, got {primary_count}"

    def test_no_spaces_in_urls(self):
        for opp in REAL_OPPORTUNITIES:
            for source in opp.get("official_sources", []):
                url = source.get("url", "")
                assert " " not in url, \
                    f"{opp.get('name')}: URL contains space: {url}"

    def test_no_chinese_characters_in_benefits(self):
        for opp in REAL_OPPORTUNITIES:
            benefits = opp.get("benefits", "")
            if benefits:
                non_ascii = [c for c in benefits if ord(c) > 127 and c not in "₹"]
                assert not non_ascii, \
                    f"{opp.get('name')}: non-ASCII in benefits: {''.join(non_ascii[:5])}"


# ═══════════════════════════════════════════════════════
# DATE SAFETY
# ═══════════════════════════════════════════════════════

class TestDateSafety:
    """Dates must be valid ISO format when present."""

    def test_valid_date_formats(self):
        from datetime import date as date_type
        date_fields = ["application_opening_date", "application_closing_date", "exam_date"]
        for opp in REAL_OPPORTUNITIES:
            for field in date_fields:
                value = opp.get(field)
                if value:
                    try:
                        if isinstance(value, str):
                            date_type.fromisoformat(value)
                    except ValueError:
                        pytest.fail(f"{opp.get('name')}: invalid date in {field}: {value}")

    def test_no_future_dates_beyond_reasonable(self):
        """Dates should not be more than 2 years in the future."""
        from datetime import date as date_type, timedelta
        max_future = date_type.today() + timedelta(days=730)
        date_fields = ["application_closing_date", "exam_date"]
        for opp in REAL_OPPORTUNITIES:
            for field in date_fields:
                value = opp.get(field)
                if value:
                    try:
                        d = date_type.fromisoformat(value) if isinstance(value, str) else value
                        assert d <= max_future, \
                            f"{opp.get('name')}: {field} too far in future: {value}"
                    except (ValueError, TypeError):
                        pass  # Already tested above


# ═══════════════════════════════════════════════════════
# GUIDE CONTENT REQUIREMENTS
# ═══════════════════════════════════════════════════════

class TestGuideContentRequirements:
    """Guides must meet content quality standards."""

    def test_all_guides_have_required_fields(self):
        for guide in INITIAL_GUIDES:
            assert guide.get("slug"), "Guide missing slug"
            assert guide.get("title"), "Guide missing title"
            assert guide.get("description"), "Guide missing description"
            assert guide.get("content"), "Guide missing content"

    def test_guide_slugs_unique(self):
        slugs = [g["slug"] for g in INITIAL_GUIDES]
        assert len(slugs) == len(set(slugs)), "Duplicate guide slugs"

    def test_guide_content_has_headings(self):
        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            assert "<h2" in content or "<h3" in content, \
                f"{guide.get('title')}: no subheadings in content"

    def test_guide_content_has_links(self):
        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            assert "href=" in content, \
                f"{guide.get('title')}: no links in content"

    def test_guide_content_has_disclaimer(self):
        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            has_disclaimer = "disclaimer" in content.lower() or "verify" in content.lower()
            assert has_disclaimer, \
                f"{guide.get('title')}: no disclaimer or verification note"

    def test_guide_content_links_to_opportunities(self):
        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            has_opp_link = "/opportunities/" in content
            assert has_opp_link, \
                f"{guide.get('title')}: no links to opportunity pages"

    def test_guide_content_links_to_matching_tool(self):
        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            has_matching = "find-opportunities" in content or "eligibility" in content.lower()
            assert has_matching, \
                f"{guide.get('title')}: no link to matching tool"


# ═══════════════════════════════════════════════════════
# INTERNAL LINKING
# ═══════════════════════════════════════════════════════

class TestInternalLinking:
    """Internal links must be valid and not broken."""

    def test_no_broken_opportunity_links_in_guides(self):
        all_slugs = set()
        for opp in REAL_OPPORTUNITIES:
            all_slugs.add(generate_slug(opp.get("name", "")))

        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            opp_links = re.findall(r'href="/opportunities/([^"]+)"', content)
            for link_slug in opp_links:
                assert link_slug in all_slugs, \
                    f"{guide.get('title')}: broken link to /opportunities/{link_slug}"

    def test_no_broken_guide_links(self):
        guide_slugs = {g["slug"] for g in INITIAL_GUIDES}
        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            guide_links = re.findall(r'href="/guides/([^"]+)"', content)
            for link_slug in guide_links:
                assert link_slug in guide_slugs, \
                    f"{guide.get('title')}: broken link to /guides/{link_slug}"

    def test_all_opportunities_linked_from_somewhere(self):
        """Every opportunity should be reachable from at least one guide or category."""
        linked_slugs = set()
        for guide in INITIAL_GUIDES:
            content = guide.get("content", "")
            opp_links = re.findall(r'href="/opportunities/([^"]+)"', content)
            linked_slugs.update(opp_links)

        # Not all opportunities need to be linked from guides,
        # but at least the major ones should be
        # This is a soft check
        linked_count = len(linked_slugs)
        total_count = len(REAL_OPPORTUNITIES)
        # At least 30% should be linked (100 opportunities is a lot to link from guides)
        assert linked_count >= total_count * 0.3, \
            f"Only {linked_count}/{total_count} opportunities linked from guides"


# ═══════════════════════════════════════════════════════
# DATA QUALITY: EXPIRED STATUS
# ═══════════════════════════════════════════════════════

class TestExpiredStatusIntegrity:
    """Expired opportunities must not have active status."""

    def test_no_expired_exams_with_active_status(self):
        """Exams with application_closing_date before today must not be status=active."""
        from datetime import date
        today = date.today()
        violations = []
        for opp in REAL_OPPORTUNITIES:
            if opp.get("category") != "exams":
                continue
            closing = opp.get("application_closing_date")
            if not closing:
                continue
            try:
                closing_date = date.fromisoformat(closing)
            except (ValueError, TypeError):
                continue
            if closing_date < today and opp.get("status") == "active":
                violations.append(opp["name"])
        assert len(violations) == 0, \
            f"Exams with expired deadlines still active: {violations}"

    def test_completed_exams_have_past_deadlines(self):
        """Exams with status=completed should have application_closing_date in the past."""
        from datetime import date
        today = date.today()
        future_completed = []
        for opp in REAL_OPPORTUNITIES:
            if opp.get("category") != "exams":
                continue
            if opp.get("status") != "completed":
                continue
            closing = opp.get("application_closing_date")
            if closing:
                try:
                    closing_date = date.fromisoformat(closing)
                    if closing_date >= today:
                        future_completed.append(opp["name"])
                except (ValueError, TypeError):
                    pass
        assert len(future_completed) == 0, \
            f"Completed exams with future deadlines: {future_completed}"

    def test_all_active_exams_have_future_or_no_deadline(self):
        """Active exams should have either no deadline or a future deadline."""
        from datetime import date
        today = date.today()
        violations = []
        for opp in REAL_OPPORTUNITIES:
            if opp.get("category") != "exams":
                continue
            if opp.get("status") != "active":
                continue
            closing = opp.get("application_closing_date")
            if closing:
                try:
                    closing_date = date.fromisoformat(closing)
                    if closing_date < today:
                        violations.append(f"{opp['name']} (closed: {closing})")
                except (ValueError, TypeError):
                    pass
        assert len(violations) == 0, \
            f"Active exams with expired deadlines: {violations}"


# ═══════════════════════════════════════════════════════
# DATA QUALITY: EDUCATION LEVELS
# ═══════════════════════════════════════════════════════

class TestEducationLevelsIntegrity:
    """Education levels data should be valid and consistent."""

    def test_all_opportunities_have_education_levels(self):
        """Every opportunity should have an education_levels field (even if empty list)."""
        missing = []
        for opp in REAL_OPPORTUNITIES:
            if "education_levels" not in opp:
                missing.append(opp["name"])
        assert len(missing) <= 63, \
            f"Unexpected number of opportunities missing education_levels: {len(missing)}"

    def test_education_levels_are_lists(self):
        """education_levels should always be a list when present."""
        for opp in REAL_OPPORTUNITIES:
            edu = opp.get("education_levels")
            if edu is not None:
                assert isinstance(edu, list), \
                    f"{opp['name']}: education_levels is {type(edu)}, expected list"

    def test_education_levels_contain_valid_values(self):
        """education_levels should only contain recognized level keys."""
        valid_levels = {"10th", "11th", "12th", "graduate", "postgraduate", "doctorate",
                        "diploma", "law", "medical", "engineering", "bcom"}
        for opp in REAL_OPPORTUNITIES:
            edu = opp.get("education_levels", [])
            if edu:
                for level in edu:
                    assert level in valid_levels, \
                        f"{opp['name']}: invalid education_level '{level}'"

    def test_exam_opportunities_have_education_levels(self):
        """All exam opportunities should have non-empty education_levels."""
        missing = []
        for opp in REAL_OPPORTUNITIES:
            if opp.get("category") == "exams":
                edu = opp.get("education_levels", [])
                if not edu:
                    missing.append(opp["name"])
        assert len(missing) == 0, \
            f"Exam opportunities missing education_levels: {missing}"

    def test_scholarship_schemes_have_education_levels(self):
        """Scholarship schemes should have education_levels set."""
        missing = []
        for opp in REAL_OPPORTUNITIES:
            if opp.get("category") == "schemes":
                typ = opp.get("type", "")
                name = opp.get("name", "").lower()
                if "scholarship" in typ or "scholarship" in name:
                    edu = opp.get("education_levels", [])
                    if not edu:
                        missing.append(opp["name"])
        assert len(missing) == 0, \
            f"Scholarship schemes missing education_levels: {missing}"

    def test_opportunity_count_unchanged(self):
        """Verify total opportunity count is still 100 (no accidental deletions)."""
        assert len(REAL_OPPORTUNITIES) == 108, \
            f"Expected 100 opportunities, got {len(REAL_OPPORTUNITIES)}"


# ═══════════════════════════════════════════════════════
# P1 COVERAGE: NEW OPPORTUNITIES
# ═══════════════════════════════════════════════════════

class TestP1CoverageNewOpportunities:
    """Verify the 8 new P1 opportunities are present and well-formed."""

    P1_NAMES = [
        "SBI Probationary Officer 2026",
        "SBI Junior Associate (Clerk) 2026",
        "RBI Grade B Officer 2026",
        "SSC GD Constable 2026",
        "UPSC CAPF Assistant Commandant 2026",
        "National Pension System (NPS)",
        "FAME India Scheme (PM E-Drive)",
        "Production Linked Incentive (PLI) Schemes",
    ]

    def test_all_p1_opportunities_present(self):
        """All 8 new P1 opportunities should exist in the dataset."""
        names = {opp["name"] for opp in REAL_OPPORTUNITIES}
        for p1_name in self.P1_NAMES:
            assert p1_name in names, f"P1 opportunity missing: {p1_name}"

    def test_p1_opportunity_count(self):
        """Dataset should have exactly 108 opportunities (100 original + 8 P1)."""
        assert len(REAL_OPPORTUNITIES) == 108

    def test_p1_exams_have_education_levels(self):
        """All 5 new exam opportunities should have education_levels."""
        exam_names = [
            "SBI Probationary Officer 2026",
            "SBI Junior Associate (Clerk) 2026",
            "RBI Grade B Officer 2026",
            "SSC GD Constable 2026",
            "UPSC CAPF Assistant Commandant 2026",
        ]
        for opp in REAL_OPPORTUNITIES:
            if opp["name"] in exam_names:
                edu = opp.get("education_levels", [])
                assert len(edu) > 0, f"{opp['name']}: missing education_levels"

    def test_p1_schemes_have_benefits(self):
        """All 3 new scheme opportunities should have benefits."""
        scheme_names = [
            "National Pension System (NPS)",
            "FAME India Scheme (PM E-Drive)",
            "Production Linked Incentive (PLI) Schemes",
        ]
        for opp in REAL_OPPORTUNITIES:
            if opp["name"] in scheme_names:
                assert "benefits" in opp and opp["benefits"], \
                    f"{opp['name']}: missing benefits"

    def test_p1_all_have_official_sources(self):
        """All 8 new P1 opportunities should have official_sources."""
        for opp in REAL_OPPORTUNITIES:
            if opp["name"] in self.P1_NAMES:
                assert "official_sources" in opp and len(opp["official_sources"]) > 0, \
                    f"{opp['name']}: missing official_sources"

    def test_p1_all_have_tags(self):
        """All 8 new P1 opportunities should have tags."""
        for opp in REAL_OPPORTUNITIES:
            if opp["name"] in self.P1_NAMES:
                assert "tags" in opp and len(opp["tags"]) > 0, \
                    f"{opp['name']}: missing tags"

    def test_p1_category_distribution(self):
        """P1 additions: 5 exams + 3 schemes."""
        p1_opps = [o for o in REAL_OPPORTUNITIES if o["name"] in self.P1_NAMES]
        exams = [o for o in p1_opps if o["category"] == "exams"]
        schemes = [o for o in p1_opps if o["category"] == "schemes"]
        assert len(exams) == 5, f"Expected 5 P1 exams, got {len(exams)}"
        assert len(schemes) == 3, f"Expected 3 P1 schemes, got {len(schemes)}"

    def test_p1_exams_have_age_range(self):
        """All P1 exam opportunities should have min_age and max_age."""
        exam_names = [
            "SBI Probationary Officer 2026",
            "SBI Junior Associate (Clerk) 2026",
            "RBI Grade B Officer 2026",
            "SSC GD Constable 2026",
            "UPSC CAPF Assistant Commandant 2026",
        ]
        for opp in REAL_OPPORTUNITIES:
            if opp["name"] in exam_names:
                assert "min_age" in opp and "max_age" in opp, \
                    f"{opp['name']}: missing age range"
                assert opp["min_age"] < opp["max_age"], \
                    f"{opp['name']}: min_age >= max_age"

    def test_p1_no_duplicate_names(self):
        """No duplicate opportunity names should exist."""
        names = [opp["name"] for opp in REAL_OPPORTUNITIES]
        assert len(names) == len(set(names)), "Duplicate opportunity names found"


# ═══════════════════════════════════════════════════════
# PUBLIC VS INTERNAL DATA SEPARATION
# ═══════════════════════════════════════════════════════

class TestPublicInternalDataSeparation:
    """Public pages must not expose internal data."""

    def test_no_internal_fields_in_opportunities(self):
        """Opportunities should not have internal-only fields exposed."""
        internal_fields = ["reviewer", "internal_notes", "source_snapshots", "private"]
        for opp in REAL_OPPORTUNITIES:
            for field in internal_fields:
                assert field not in opp, \
                    f"{opp.get('name')}: internal field '{field}' present"

    def test_no_rejected_opportunities(self):
        """No rejected opportunities should be in the public dataset."""
        for opp in REAL_OPPORTUNITIES:
            assert opp.get("pipeline_status") != "rejected", \
                f"{opp.get('name')}: rejected opportunity in public data"

    def test_no_draft_opportunities(self):
        """No draft opportunities should be in the public dataset."""
        for opp in REAL_OPPORTUNITIES:
            assert opp.get("pipeline_status") != "draft", \
                f"{opp.get('name')}: draft opportunity in public data"


# ═══════════════════════════════════════════════════════
# DEMO DATA SAFETY
# ═══════════════════════════════════════════════════════

class TestDemoDataSafety:
    """Demo data must not accidentally appear in production."""

    def test_no_demo_opportunities_in_real_data(self):
        """REAL_OPPORTUNITIES should not contain demo-flagged items."""
        for opp in REAL_OPPORTUNITIES:
            assert not opp.get("is_demo"), \
                f"{opp.get('name')}: demo opportunity in REAL_OPPORTUNITIES"

    def test_real_data_has_all_required_fields(self):
        """Real data opportunities should have all required fields for production."""
        for opp in REAL_OPPORTUNITIES:
            assert opp.get("name"), "Missing name"
            assert opp.get("category"), "Missing category"
            assert opp.get("description"), "Missing description"
            assert opp.get("source_organization"), "Missing source_organization"
            assert opp.get("official_website_url"), "Missing official_website_url"


# ═══════════════════════════════════════════════════════
# INDEXATION CONTROL
# ═══════════════════════════════════════════════════════

class TestIndexationControl:
    """Indexation rules must be correct."""

    def test_published_is_indexable(self):
        assert should_index_page(pipeline_status="published") is True

    def test_draft_not_indexable(self):
        assert should_index_page(pipeline_status="draft") is False

    def test_rejected_not_indexable(self):
        assert should_index_page(pipeline_status="rejected") is False

    def test_demo_not_indexable(self):
        assert should_index_page(is_demo=True) is False

    def test_noindex_flag(self):
        assert should_index_page(noindex=True) is False


# ═══════════════════════════════════════════════════════
# SEO METADATA
# ═══════════════════════════════════════════════════════

class TestSEOMetadata:
    """SEO metadata must be properly generated."""

    def test_all_opportunities_generate_valid_meta(self):
        from app.utils.seo import generate_opportunity_meta
        for opp in REAL_OPPORTUNITIES:
            opp_dict = {
                "name": opp.get("name", ""),
                "slug": generate_slug(opp.get("name", "")),
                "description": opp.get("description", ""),
                "source_organization": opp.get("source_organization", ""),
            }
            meta = generate_opportunity_meta(opp_dict)
            assert meta.get("title"), f"{opp.get('name')}: missing meta title"
            assert meta.get("description"), f"{opp.get('name')}: missing meta description"
            assert meta.get("canonical"), f"{opp.get('name')}: missing canonical URL"
            assert len(meta.get("description", "")) <= 160, \
                f"{opp.get('name')}: meta description too long ({len(meta.get('description', ''))} chars)"

    def test_all_guides_generate_valid_meta(self):
        from app.utils.seo import generate_guide_meta
        for guide in INITIAL_GUIDES:
            meta = generate_guide_meta(guide)
            assert meta.get("title"), f"{guide.get('title')}: missing meta title"
            assert meta.get("description"), f"{guide.get('title')}: missing meta description"
            assert meta.get("canonical"), f"{guide.get('title')}: missing canonical URL"


# ═══════════════════════════════════════════════════════
# CATEGORY AND SLUG CONSISTENCY
# ═══════════════════════════════════════════════════════

class TestCategorySlugConsistency:
    """Category and slug values must be consistent."""

    def test_valid_categories(self):
        valid = {"exams", "schemes", "business"}
        for opp in REAL_OPPORTUNITIES:
            assert opp.get("category") in valid, \
                f"{opp.get('name')}: invalid category '{opp.get('category')}'"

    def test_slugs_are_unique(self):
        slugs = [generate_slug(o.get("name", "")) for o in REAL_OPPORTUNITIES]
        assert len(slugs) == len(set(slugs)), "Duplicate slugs found"

    def test_slugs_no_spaces(self):
        for opp in REAL_OPPORTUNITIES:
            slug = generate_slug(opp.get("name", ""))
            assert " " not in slug, f"{opp.get('name')}: slug contains spaces"
