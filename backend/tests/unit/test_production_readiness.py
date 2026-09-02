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
