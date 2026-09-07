"""
Phase 8 — SEO Tests.

Tests meta tags, canonical URLs, sitemap, robots.txt, JSON-LD,
breadcrumbs, noindex search pages, and slug generation.
"""

import pytest
import re
import xml.etree.ElementTree as ET

from app.utils.seo import (
    generate_slug,
    generate_meta_tags,
    generate_opportunity_meta,
    generate_category_meta,
    generate_state_meta,
    generate_education_meta,
    generate_guide_meta,
    generate_website_schema,
    generate_organization_schema,
    generate_breadcrumb_schema,
    generate_opportunity_schema,
    generate_faq_schema,
    generate_category_schema,
    generate_guide_schema,
    get_opportunity_breadcrumbs,
    get_category_breadcrumbs,
    get_state_breadcrumbs,
    get_education_breadcrumbs,
    get_guide_breadcrumbs,
    get_related_opportunities,
    get_related_guides,
    should_index_page,
    generate_sitemap_entry,
    SITE_URL,
    SITE_NAME,
)
from app.utils.seed_guides import INITIAL_GUIDES


# ═══════════════════════════════════════════════════════
# SLUG GENERATION
# ═══════════════════════════════════════════════════════

class TestSlugGeneration:
    def test_basic_slug(self):
        assert generate_slug("SSC CGL") == "ssc-cgl"

    def test_special_characters(self):
        assert generate_slug("PM-KISAN Samman Nidhi") == "pm-kisan-samman-nidhi"

    def test_multiple_spaces(self):
        assert generate_slug("  Hello   World  ") == "hello-world"

    def test_empty_string(self):
        assert generate_slug("") == ""

    def test_numbers(self):
        assert generate_slug("RRB Group D 2026") == "rrb-group-d-2026"


# ═══════════════════════════════════════════════════════
# META TAGS
# ═══════════════════════════════════════════════════════

class TestMetaTags:
    def test_basic_meta(self):
        meta = generate_meta_tags(
            title="Test Page",
            description="Test description",
            canonical_url=f"{SITE_URL}/test",
        )
        assert meta["title"] == f"Test Page — {SITE_NAME}"
        assert meta["description"] == "Test description"
        assert meta["canonical"] == f"{SITE_URL}/test"
        assert meta["robots"] == "index, follow"

    def test_noindex(self):
        meta = generate_meta_tags(
            title="Test",
            description="Desc",
            canonical_url=f"{SITE_URL}/test",
            noindex=True,
        )
        assert meta["robots"] == "noindex, follow"

    def test_nofollow(self):
        meta = generate_meta_tags(
            title="Test",
            description="Desc",
            canonical_url=f"{SITE_URL}/test",
            nofollow=True,
        )
        assert meta["robots"] == "nofollow"

    def test_noindex_nofollow(self):
        meta = generate_meta_tags(
            title="Test",
            description="Desc",
            canonical_url=f"{SITE_URL}/test",
            noindex=True,
            nofollow=True,
        )
        assert meta["robots"] == "noindex, nofollow"

    def test_open_graph(self):
        meta = generate_meta_tags(
            title="OG Title",
            description="OG Desc",
            canonical_url=f"{SITE_URL}/test",
            og_type="article",
        )
        assert meta["og_title"] == "OG Title"
        assert meta["og_type"] == "article"
        assert meta["og_site_name"] == SITE_NAME

    def test_twitter_card(self):
        meta = generate_meta_tags(
            title="Title",
            description="Desc",
            canonical_url=f"{SITE_URL}/test",
        )
        assert meta["twitter_card"] == "summary_large_image"


# ═══════════════════════════════════════════════════════
# OPPORTUNITY META
# ═══════════════════════════════════════════════════════

class TestOpportunityMeta:
    def test_opportunity_meta(self):
        opp = {
            "name": "SSC CGL 2026",
            "slug": "ssc-cgl-2026",
            "description": "Staff Selection Commission CGL exam",
            "source_organization": "SSC",
        }
        meta = generate_opportunity_meta(opp)
        assert "SSC CGL 2026" in meta["title"]
        assert meta["canonical"] == f"{SITE_URL}/opportunities/ssc-cgl-2026"
        assert meta["og_type"] == "article"

    def test_long_description_truncated(self):
        opp = {
            "name": "Test",
            "slug": "test",
            "description": "x" * 200,
        }
        meta = generate_opportunity_meta(opp)
        assert len(meta["description"]) <= 160


# ═══════════════════════════════════════════════════════
# CATEGORY / STATE / EDUCATION META
# ═══════════════════════════════════════════════════════

class TestCategoryMeta:
    def test_category_meta(self):
        meta = generate_category_meta("exams", "Exams", "Test description")
        assert meta["canonical"] == f"{SITE_URL}/exams"
        assert "Exams" in meta["title"]

    def test_state_meta(self):
        meta = generate_state_meta("Punjab", "Punjab description")
        assert "/states/punjab" in meta["canonical"]
        assert "Punjab" in meta["title"]
        assert meta["robots"] == "index, follow"

    def test_state_meta_noindex_follow(self):
        """State pages should have index, follow (now that filtering is fixed)."""
        meta = generate_state_meta("Delhi", "Delhi description")
        assert meta["robots"] == "index, follow"

    def test_state_meta_preserves_canonical(self):
        """State pages should preserve canonical URL structure."""
        meta = generate_state_meta("Maharashtra", "Maharashtra description")
        assert meta["canonical"] == f"{SITE_URL}/states/maharashtra"

    def test_education_meta(self):
        meta = generate_education_meta("Graduate", "Graduate description")
        assert "/education/graduate" in meta["canonical"]
        assert "Graduate" in meta["title"]

    def test_guide_meta(self):
        guide = {"slug": "test-guide", "title": "Test Guide", "description": "Guide desc"}
        meta = generate_guide_meta(guide)
        assert meta["canonical"] == f"{SITE_URL}/guides/test-guide"


# ═══════════════════════════════════════════════════════
# STRUCTURED DATA (JSON-LD)
# ═══════════════════════════════════════════════════════

class TestStructuredData:
    def test_website_schema(self):
        schema = generate_website_schema()
        assert schema["@type"] == "WebSite"
        assert schema["name"] == SITE_NAME
        assert schema["potentialAction"]["@type"] == "SearchAction"

    def test_organization_schema(self):
        schema = generate_organization_schema()
        assert schema["@type"] == "Organization"
        assert schema["name"] == SITE_NAME
        assert schema["url"] == SITE_URL
        assert schema["logo"] == f"{SITE_URL}/static/images/favicon.png"
        assert "description" in schema
        assert len(schema["description"]) > 0

    def test_organization_schema_correct_domain(self):
        """Organization schema should use production domain."""
        schema = generate_organization_schema()
        assert "svatantraavsar.online" in schema["url"]
        assert "indiaopportunityengine" not in schema["url"]

    def test_organization_schema_logo_url(self):
        """Organization logo should point to favicon."""
        schema = generate_organization_schema()
        assert schema["logo"].endswith("/static/images/favicon.png")

    def test_breadcrumb_schema(self):
        items = [
            {"name": "Home", "url": "/"},
            {"name": "Exams", "url": "/exams"},
        ]
        schema = generate_breadcrumb_schema(items)
        assert schema["@type"] == "BreadcrumbList"
        assert len(schema["itemListElement"]) == 2
        assert schema["itemListElement"][0]["position"] == 1

    def test_opportunity_schema(self):
        opp = {"name": "SSC CGL", "slug": "ssc-cgl", "description": "Exam"}
        schema = generate_opportunity_schema(opp)
        assert schema["@type"] == "Article"
        assert schema["headline"] == "SSC CGL"

    def test_faq_schema(self):
        faqs = [{"question": "Q1", "answer": "A1"}]
        schema = generate_faq_schema(faqs)
        assert schema["@type"] == "FAQPage"
        assert len(schema["mainEntity"]) == 1

    def test_category_schema(self):
        schema = generate_category_schema("Exams", "Desc", f"{SITE_URL}/exams")
        assert schema["@type"] == "CollectionPage"

    def test_guide_schema(self):
        guide = {"slug": "test", "title": "Test", "description": "Desc"}
        schema = generate_guide_schema(guide)
        assert schema["@type"] == "Article"


# ═══════════════════════════════════════════════════════
# BREADCRUMBS
# ═══════════════════════════════════════════════════════

class TestBreadcrumbs:
    def test_opportunity_breadcrumbs(self):
        opp = {"slug": "ssc-cgl", "name": "SSC CGL", "category_slug": "exams", "category_name": "exams"}
        crumbs = get_opportunity_breadcrumbs(opp)
        assert len(crumbs) == 3
        assert crumbs[0]["name"] == "Home"
        assert crumbs[1]["url"] == "/exams"
        assert crumbs[2]["name"] == "SSC CGL"

    def test_category_breadcrumbs(self):
        crumbs = get_category_breadcrumbs("exams", "Exams")
        assert len(crumbs) == 2
        assert crumbs[1]["name"] == "Exams"

    def test_state_breadcrumbs(self):
        crumbs = get_state_breadcrumbs("Punjab")
        assert len(crumbs) == 3
        assert crumbs[1]["name"] == "States"

    def test_education_breadcrumbs(self):
        crumbs = get_education_breadcrumbs("Graduate")
        assert len(crumbs) == 3
        assert crumbs[1]["name"] == "Education"

    def test_guide_breadcrumbs(self):
        guide = {"title": "Test Guide"}
        crumbs = get_guide_breadcrumbs(guide)
        assert len(crumbs) == 3
        assert crumbs[1]["name"] == "Guides"


# ═══════════════════════════════════════════════════════
# RELATED OPPORTUNITIES
# ═══════════════════════════════════════════════════════

class TestRelatedOpportunities:
    def test_same_category_ranked_higher(self):
        opps = [
            {"slug": "a", "category_slug": "exams", "tags": []},
            {"slug": "b", "category_slug": "exams", "tags": ["math"]},
            {"slug": "c", "category_slug": "schemes", "tags": []},
        ]
        related = get_related_opportunities(opps, "x", category_slug="exams")
        assert len(related) >= 2
        # Same category should be ranked higher
        assert related[0]["category_slug"] == "exams"

    def test_excludes_current(self):
        opps = [
            {"slug": "a", "category_slug": "exams", "tags": []},
            {"slug": "b", "category_slug": "exams", "tags": []},
        ]
        related = get_related_opportunities(opps, "a")
        assert all(o["slug"] != "a" for o in related)


# ═══════════════════════════════════════════════════════
# INDEXATION CONTROL
# ═══════════════════════════════════════════════════════

class TestIndexationControl:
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
# SITEMAP ENTRY
# ═══════════════════════════════════════════════════════

class TestSitemapEntry:
    def test_basic_entry(self):
        entry = generate_sitemap_entry(f"{SITE_URL}/test")
        assert entry["url"] == f"{SITE_URL}/test"
        assert entry["changefreq"] == "weekly"
        assert entry["priority"] == 0.7

    def test_with_lastmod(self):
        from datetime import date
        entry = generate_sitemap_entry(f"{SITE_URL}/test", lastmod=date(2026, 1, 1))
        assert "lastmod" in entry


# ═══════════════════════════════════════════════════════
# SITEMAP STATE EXCLUSION
# ═══════════════════════════════════════════════════════

class TestSitemapStateInclusion:
    """Verify state pages are included in sitemap."""

    def test_state_pages_can_be_in_sitemap(self):
        """Individual /states/{state} URLs should be representable in sitemap."""
        state_slugs = [
            "punjab", "maharashtra", "karnataka", "delhi", "uttar-pradesh",
            "andhra-pradesh", "bihar", "gujarat", "kerala", "tamil-nadu",
        ]
        for slug in state_slugs:
            entry = generate_sitemap_entry(f"{SITE_URL}/states/{slug}")
            assert entry["url"] == f"{SITE_URL}/states/{slug}"

    def test_opportunity_urls_still_in_sitemap(self):
        """Opportunity URLs should still be included in sitemap."""
        entry = generate_sitemap_entry(f"{SITE_URL}/opportunities/ssc-cgl", priority=0.9)
        assert entry["url"] == f"{SITE_URL}/opportunities/ssc-cgl"
        assert entry["priority"] == 0.9

    def test_guide_urls_still_in_sitemap(self):
        """Guide URLs should still be included in sitemap."""
        entry = generate_sitemap_entry(f"{SITE_URL}/guides/test-guide", priority=0.7)
        assert entry["url"] == f"{SITE_URL}/guides/test-guide"

    def test_category_urls_still_in_sitemap(self):
        """Category URLs should still be included in sitemap."""
        for cat in ["exams", "schemes", "business"]:
            entry = generate_sitemap_entry(f"{SITE_URL}/{cat}", priority=0.8)
            assert entry["url"] == f"{SITE_URL}/{cat}"

    def test_education_urls_still_in_sitemap(self):
        """Education URLs should still be included in sitemap."""
        entry = generate_sitemap_entry(f"{SITE_URL}/education/graduate", priority=0.6)
        assert entry["url"] == f"{SITE_URL}/education/graduate"

    def test_homepage_still_in_sitemap(self):
        """Homepage should still be included in sitemap."""
        entry = generate_sitemap_entry(SITE_URL, priority=1.0)
        assert entry["url"] == SITE_URL
        assert entry["priority"] == 1.0


# ═══════════════════════════════════════════════════════
# STATE PAGE ROBOTS DIRECTIVE
# ═══════════════════════════════════════════════════════

class TestStatePageRobotsDirective:
    """Verify state pages have correct robots directives."""

    def test_all_state_pages_have_noindex(self):
        """Every valid state page should have index, follow (filtering fixed)."""
        from app.services.seo_service import INDIAN_STATES
        for state in INDIAN_STATES:
            meta = generate_state_meta(state, f"Description for {state}")
            assert meta["robots"] == "index, follow", f"State {state} should have index, follow"

    def test_state_pages_not_index_follow(self):
        """State pages should now have index, follow (noindex removed)."""
        meta = generate_state_meta("Punjab", "Punjab description")
        assert meta["robots"] == "index, follow"

    def test_state_pages_not_nofollow(self):
        """State pages should NOT have nofollow (links should still be followed)."""
        meta = generate_state_meta("Punjab", "Punjab description")
        assert "nofollow" not in meta["robots"]

    def test_state_canonical_urls_preserved(self):
        """State pages should preserve canonical URL structure."""
        from app.services.seo_service import INDIAN_STATES
        for state in INDIAN_STATES[:5]:  # Test first 5 states
            meta = generate_state_meta(state, f"Description for {state}")
            slug = state.lower().replace(" ", "-")
            assert f"/states/{slug}" in meta["canonical"]


# ═══════════════════════════════════════════════════════
# GUIDE DATA INTEGRITY
# ═══════════════════════════════════════════════════════

class TestGuideDataIntegrity:
    def test_all_guides_have_required_fields(self):
        for guide in INITIAL_GUIDES:
            assert "slug" in guide, f"Guide missing slug"
            assert "title" in guide, f"Guide missing title"
            assert "description" in guide, f"Guide missing description"
            assert "content" in guide, f"Guide missing content"
            assert len(guide["slug"]) > 0, f"Empty slug"
            assert len(guide["title"]) > 0, f"Empty title"

    def test_guide_slugs_unique(self):
        slugs = [g["slug"] for g in INITIAL_GUIDES]
        assert len(slugs) == len(set(slugs)), "Duplicate guide slugs"

    def test_guide_count(self):
        assert len(INITIAL_GUIDES) >= 10


# ═══════════════════════════════════════════════════════
# HTML STRUCTURE
# ═══════════════════════════════════════════════════════

class TestHTMLStructure:
    """Verify templates produce valid SEO HTML."""

    def test_meta_tag_format(self):
        """Meta tags should have proper format."""
        meta = generate_meta_tags("Title", "Desc", f"{SITE_URL}/test")
        # All required fields
        assert "title" in meta
        assert "description" in meta
        assert "canonical" in meta
        assert "robots" in meta
        assert "og_title" in meta
        assert "og_description" in meta
        assert "og_url" in meta
        assert "og_image" in meta
        assert "twitter_card" in meta

    def test_schema_json_serializable(self):
        """All schemas should be JSON-serializable."""
        import json
        schemas = [
            generate_website_schema(),
            generate_organization_schema(),
            generate_breadcrumb_schema([{"name": "Home", "url": "/"}]),
            generate_opportunity_schema({"name": "Test", "slug": "test", "description": "Desc"}),
            generate_faq_schema([{"question": "Q", "answer": "A"}]),
            generate_category_schema("Exams", "Desc", f"{SITE_URL}/exams"),
            generate_guide_schema({"slug": "test", "title": "Test", "description": "Desc"}),
        ]
        for schema in schemas:
            serialized = json.dumps(schema)
            assert isinstance(serialized, str)

    def test_homepage_contains_both_schemas(self):
        """Homepage should contain both WebSite and Organization schemas."""
        schemas = [generate_website_schema(), generate_organization_schema()]
        schema_types = [s["@type"] for s in schemas]
        assert "WebSite" in schema_types
        assert "Organization" in schema_types
        assert len(schemas) == 2


# ═══════════════════════════════════════════════════════
# ROBOTS.TXT CONTENT
# ═══════════════════════════════════════════════════════

class TestRobotsContent:
    """Verify robots.txt content rules against actual generated output."""

    @pytest.mark.asyncio
    async def test_robots_txt_contains_required_disallows(self):
        """robots.txt must contain all required Disallow directives."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")

        required_disallows = [
            "Disallow: /api/",
            "Disallow: /admin/",
            "Disallow: /search",
            "Disallow: /profile/",
            "Disallow: /suggest",
            "Disallow: /find-opportunities",
        ]
        for rule in required_disallows:
            assert rule in content, f"robots.txt missing: {rule}"

    @pytest.mark.asyncio
    async def test_robots_txt_allows_public_pages(self):
        """robots.txt must Allow all public indexable pages."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")

        required_allows = [
            "Allow: /",
            "Allow: /opportunities/",
            "Allow: /exams",
            "Allow: /schemes",
            "Allow: /business",
            "Allow: /states/",
            "Allow: /education/",
            "Allow: /guides/",
            "Allow: /sitemap.xml",
        ]
        for rule in required_allows:
            assert rule in content, f"robots.txt missing: {rule}"

    @pytest.mark.asyncio
    async def test_robots_txt_has_sitemap_reference(self):
        """robots.txt must point to the sitemap."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")

        assert "Sitemap:" in content

    @pytest.mark.asyncio
    async def test_robots_txt_no_stale_find_opportunities_rule(self):
        """robots.txt must not contain the old .html? query-string rule."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")

        assert "find-opportunities.html?" not in content


# ═══════════════════════════════════════════════════════
# ANALYTICS HOOKS
# ═══════════════════════════════════════════════════════

class TestAnalyticsHooks:
    """Verify analytics hooks exist and are callable."""

    def test_track_opportunity_view(self):
        from app.utils.analytics import track_opportunity_view
        # Should not raise
        track_opportunity_view("test", "Test Opp", "exams")

    def test_track_guide_view(self):
        from app.utils.analytics import track_guide_view
        track_guide_view("test-guide", "Test Guide")

    def test_track_search(self):
        from app.utils.analytics import track_search
        track_search("ssc", 5)

    def test_track_category_view(self):
        from app.utils.analytics import track_category_view
        track_category_view("exams", "Exams")


# ═══════════════════════════════════════════════════════
# OG IMAGE
# ═══════════════════════════════════════════════════════

class TestOGImage:
    """Verify OG image exists and is correctly referenced."""

    def test_og_image_url_uses_production_domain(self):
        """DEFAULT_OG_IMAGE must point to the production domain."""
        from app.utils.seo import DEFAULT_OG_IMAGE
        assert DEFAULT_OG_IMAGE.startswith("https://svatantraavsar.online/")
        assert "indiaopportunityengine" not in DEFAULT_OG_IMAGE

    def test_og_image_url_points_to_frontend_assets(self):
        """OG image URL must resolve through the /frontend static mount."""
        from app.utils.seo import DEFAULT_OG_IMAGE
        assert "/frontend/assets/" in DEFAULT_OG_IMAGE

    def test_og_image_file_exists(self):
        """The OG image file must exist on disk."""
        import os
        og_path = os.path.join(
            os.path.dirname(__file__), "..", "..", "..",
            "frontend", "assets", "og-default.png"
        )
        assert os.path.isfile(og_path), f"OG image missing at {og_path}"

    def test_og_image_is_valid_png(self):
        """The OG image must be a valid PNG file."""
        import os
        from PIL import Image
        og_path = os.path.join(
            os.path.dirname(__file__), "..", "..", "..",
            "frontend", "assets", "og-default.png"
        )
        img = Image.open(og_path)
        assert img.format == "PNG"
        assert img.size[0] >= 1200, f"OG image too narrow: {img.size[0]}px"
        assert img.size[1] >= 630, f"OG image too short: {img.size[1]}px"

    def test_meta_tags_use_correct_og_image(self):
        """Generated meta tags must reference the correct OG image URL."""
        meta = generate_meta_tags("Test", "Desc", f"{SITE_URL}/test")
        assert "svatantraavsar.online/frontend/assets/og-default.png" in meta["og_image"]

    def test_og_image_not_keyword_stuffed(self):
        """OG image alt text must not be keyword-stuffed."""
        from app.utils.seo import DEFAULT_OG_IMAGE
        # The URL itself should not contain excessive keywords
        assert DEFAULT_OG_IMAGE.count("government") < 3
        assert DEFAULT_OG_IMAGE.count("opportunity") < 3


# ═══════════════════════════════════════════════════════
# SITEMAP HUB PAGES
# ═══════════════════════════════════════════════════════

class TestSitemapHubPages:
    """Verify hub index pages are included in the sitemap."""

    @pytest.mark.asyncio
    async def test_sitemap_contains_education_hub(self):
        """Sitemap must include /education hub page."""
        from unittest.mock import AsyncMock, MagicMock, patch
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        assert f"{SITE_URL}/education\n" in content or f"{SITE_URL}/education<" in content

    @pytest.mark.asyncio
    async def test_sitemap_contains_states_hub(self):
        """Sitemap must include /states hub page."""
        from unittest.mock import AsyncMock, MagicMock, patch
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        assert f"{SITE_URL}/states\n" in content or f"{SITE_URL}/states<" in content

    @pytest.mark.asyncio
    async def test_sitemap_contains_guides_hub(self):
        """Sitemap must include /guides hub page."""
        from unittest.mock import AsyncMock, MagicMock, patch
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        assert f"{SITE_URL}/guides\n" in content or f"{SITE_URL}/guides<" in content

    @pytest.mark.asyncio
    async def test_sitemap_hub_pages_have_correct_priority(self):
        """Hub pages should have appropriate priority values."""
        from unittest.mock import AsyncMock, MagicMock, patch
        import xml.etree.ElementTree as ET
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        root = ET.fromstring(content)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = root.findall("s:url", ns)
        hub_priorities = {}
        for url_elem in urls:
            loc = url_elem.find("s:loc", ns).text
            priority = url_elem.find("s:priority", ns).text
            if loc in [f"{SITE_URL}/education", f"{SITE_URL}/states", f"{SITE_URL}/guides"]:
                hub_priorities[loc] = priority
        assert hub_priorities.get(f"{SITE_URL}/education") == "0.6"
        assert hub_priorities.get(f"{SITE_URL}/states") == "0.6"
        assert hub_priorities.get(f"{SITE_URL}/guides") == "0.7"

    @pytest.mark.asyncio
    async def test_sitemap_valid_xml(self):
        """Sitemap must be valid XML."""
        from unittest.mock import AsyncMock, MagicMock, patch
        import xml.etree.ElementTree as ET
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        root = ET.fromstring(content)
        assert root.tag.endswith("urlset")

    @pytest.mark.asyncio
    async def test_sitemap_url_count_minimum(self):
        """Sitemap should contain at least homepage + 3 categories + 3 hubs + education + states + guides."""
        from unittest.mock import AsyncMock, MagicMock, patch
        import xml.etree.ElementTree as ET
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        root = ET.fromstring(content)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = root.findall("s:url", ns)
        assert len(urls) >= 20, f"Sitemap too small: {len(urls)} URLs"

    @pytest.mark.asyncio
    async def test_sitemap_no_noindex_pages(self):
        """Sitemap must not contain pages that are noindexed."""
        from unittest.mock import AsyncMock, MagicMock, patch
        import xml.etree.ElementTree as ET
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        root = ET.fromstring(content)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = root.findall("s:url", ns)
        locs = [url_elem.find("s:loc", ns).text for url_elem in urls]
        assert f"{SITE_URL}/search" not in locs
        assert f"{SITE_URL}/find-opportunities" not in locs

    @pytest.mark.asyncio
    async def test_sitemap_no_admin_pages(self):
        """Sitemap must not contain admin pages."""
        from unittest.mock import AsyncMock, MagicMock, patch
        import xml.etree.ElementTree as ET
        from app.api.v1.seo import sitemap
        mock_result = MagicMock()
        mock_result.all.return_value = []
        mock_session = AsyncMock()
        mock_session.execute = AsyncMock(return_value=mock_result)
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=mock_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)
        with patch("app.core.database.async_session_factory", return_value=mock_ctx):
            response = await sitemap()
        content = response.body.decode("utf-8")
        root = ET.fromstring(content)
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = root.findall("s:url", ns)
        locs = [url_elem.find("s:loc", ns).text for url_elem in urls]
        assert not any("/admin/" in loc for loc in locs)


# ═══════════════════════════════════════════════════════
# GUIDE STRUCTURED DATA
# ═══════════════════════════════════════════════════════

class TestGuideStructuredData:
    """Verify guide pages emit correct structured data."""

    def test_guide_schema_has_article_type(self):
        """Guide schema must be of type Article."""
        guide = {"slug": "test-guide", "title": "Test Guide", "description": "A test guide."}
        schema = generate_guide_schema(guide)
        assert schema["@type"] == "Article"

    def test_guide_schema_has_correct_url(self):
        """Guide schema URL must use production domain."""
        guide = {"slug": "test-guide", "title": "Test Guide", "description": "A test guide."}
        schema = generate_guide_schema(guide)
        assert schema["url"] == f"{SITE_URL}/guides/test-guide"
        assert "svatantraavsar.online" in schema["url"]
        assert "indiaopportunityengine" not in schema["url"]

    def test_guide_schema_has_publisher(self):
        """Guide schema must include publisher Organization."""
        guide = {"slug": "test-guide", "title": "Test Guide", "description": "A test guide."}
        schema = generate_guide_schema(guide)
        assert "publisher" in schema
        assert schema["publisher"]["@type"] == "Organization"
        assert schema["publisher"]["name"] == SITE_NAME

    def test_guide_schema_headline_matches_title(self):
        """Guide schema headline should match the guide title."""
        guide = {"slug": "my-guide", "title": "My Guide Title", "description": "Desc"}
        schema = generate_guide_schema(guide)
        assert schema["headline"] == "My Guide Title"

    def test_guide_schema_is_json_serializable(self):
        """Guide schema must be valid JSON."""
        import json
        guide = {"slug": "test", "title": "Test", "description": "Desc"}
        schema = generate_guide_schema(guide)
        serialized = json.dumps(schema)
        parsed = json.loads(serialized)
        assert parsed["@type"] == "Article"

    def test_guide_breadcrumb_schema_has_three_items(self):
        """Guide breadcrumb should have Home > Guides > Guide Title."""
        guide = {"title": "My Guide"}
        crumbs = get_guide_breadcrumbs(guide)
        assert len(crumbs) == 3
        assert crumbs[0]["name"] == "Home"
        assert crumbs[1]["name"] == "Guides"
        assert crumbs[2]["name"] == "My Guide"
        assert "url" not in crumbs[2]

    def test_guide_breadcrumb_schema_urls_use_production_domain(self):
        """Guide breadcrumb URLs must use production domain."""
        guide = {"title": "Test"}
        crumbs = get_guide_breadcrumbs(guide)
        breadcrumb_schema = generate_breadcrumb_schema(crumbs)
        for item in breadcrumb_schema["itemListElement"]:
            if "item" in item:
                assert item["item"].startswith("https://svatantraavsar.online/")

    def test_all_seed_guides_have_valid_schema(self):
        """Every seed guide must produce a valid schema."""
        import json
        for guide in INITIAL_GUIDES:
            schema = generate_guide_schema(guide)
            assert schema["@type"] == "Article"
            assert schema["headline"] == guide["title"]
            assert f"{SITE_URL}/guides/{guide['slug']}" == schema["url"]
            serialized = json.dumps(schema)
            assert isinstance(serialized, str)

    def test_guide_schema_no_stale_domain(self):
        """Guide schema must not reference the old domain."""
        import json
        guide = {"slug": "test", "title": "Test", "description": "Desc"}
        schema = generate_guide_schema(guide)
        serialized = json.dumps(schema)
        assert "indiaopportunityengine" not in serialized

    @pytest.mark.asyncio
    async def test_guide_page_emits_schemas(self):
        """The guide detail route must include Article and BreadcrumbList schemas."""
        from app.services.seo_service import SEOService
        from app.utils.seed_guides import INITIAL_GUIDES
        seo_svc = SEOService()
        guide = INITIAL_GUIDES[0]
        context = seo_svc.get_guide_context(guide, all_guides=INITIAL_GUIDES, opportunities=[])
        schemas = context.get("schemas", [])
        schema_types = [s.get("@type") for s in schemas]
        assert "Article" in schema_types, f"Article schema missing from guide context: {schema_types}"
        assert "BreadcrumbList" in schema_types, f"BreadcrumbList schema missing from guide context: {schema_types}"


# ═══════════════════════════════════════════════════════
# ROBOTS.TXT COMPREHENSIVE
# ═══════════════════════════════════════════════════════

class TestRobotsTxtComprehensive:
    """Comprehensive robots.txt verification."""

    @pytest.mark.asyncio
    async def test_robots_txt_accessible(self):
        """robots.txt must return 200."""
        from app.api.v1.seo import robots
        response = await robots()
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_robots_txt_declares_sitemap(self):
        """robots.txt must declare the sitemap URL."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")
        assert f"Sitemap: {SITE_URL}/sitemap.xml" in content

    @pytest.mark.asyncio
    async def test_robots_txt_allows_all_public_pages(self):
        """robots.txt must allow all indexable public pages."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")
        allowed = [
            "Allow: /",
            "Allow: /exams",
            "Allow: /schemes",
            "Allow: /business",
            "Allow: /states/",
            "Allow: /education/",
            "Allow: /guides/",
            "Allow: /opportunities/",
        ]
        for rule in allowed:
            assert rule in content, f"robots.txt missing: {rule}"

    @pytest.mark.asyncio
    async def test_robots_txt_disallows_all_private_pages(self):
        """robots.txt must disallow all private/admin pages."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")
        disallowed = [
            "Disallow: /api/",
            "Disallow: /admin/",
            "Disallow: /internal/",
            "Disallow: /profile/",
            "Disallow: /private/",
            "Disallow: /suggest",
            "Disallow: /find-opportunities",
        ]
        for rule in disallowed:
            assert rule in content, f"robots.txt missing: {rule}"

    @pytest.mark.asyncio
    async def test_robots_txt_disallows_search(self):
        """robots.txt must disallow search results pages."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")
        assert "Disallow: /search?" in content

    @pytest.mark.asyncio
    async def test_robots_txt_no_admin_in_allow(self):
        """robots.txt must not Allow any admin paths."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")
        assert "Allow: /admin" not in content

    @pytest.mark.asyncio
    async def test_robots_txt_uses_production_domain(self):
        """Sitemap reference in robots.txt must use production domain."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")
        assert "svatantraavsar.online" in content
        assert "indiaopportunityengine" not in content


# ═══════════════════════════════════════════════════════
# ADS.TXT
# ═══════════════════════════════════════════════════════

class TestAdsTxt:
    """Verify ads.txt endpoint for Google AdSense."""

    @pytest.mark.asyncio
    async def test_ads_txt_returns_200(self):
        """GET /ads.txt must return HTTP 200."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_ads_txt_content_type_is_plain_text(self):
        """Content-Type must be text/plain."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        assert response.media_type == "text/plain"

    @pytest.mark.asyncio
    async def test_ads_txt_contains_publisher_record(self):
        """Response must contain the correct Google AdSense publisher record."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        content = response.body.decode("utf-8")
        assert "google.com, pub-9498518860462286, DIRECT, f08c47fec0942fa0" in content

    @pytest.mark.asyncio
    async def test_ads_txt_no_html(self):
        """Response must not contain HTML tags."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        content = response.body.decode("utf-8")
        assert "<html" not in content.lower()
        assert "<body" not in content.lower()
        assert "<!" not in content

    @pytest.mark.asyncio
    async def test_ads_txt_no_json(self):
        """Response must not be JSON."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        content = response.body.decode("utf-8")
        assert not content.strip().startswith("{")
        assert not content.strip().startswith("[")

    @pytest.mark.asyncio
    async def test_ads_txt_no_redirect(self):
        """Response must not be a redirect."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        assert response.status_code < 300

    @pytest.mark.asyncio
    async def test_ads_txt_publisher_id_correct(self):
        """Publisher ID must be pub-9498518860462286."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        content = response.body.decode("utf-8")
        assert "pub-9498518860462286" in content
        assert "pub-9498518860462286" in content

    @pytest.mark.asyncio
    async def test_ads_txt_record_format(self):
        """Record must follow ads.txt specification format."""
        from app.api.v1.seo import ads_txt
        response = await ads_txt()
        content = response.body.decode("utf-8").strip()
        parts = content.split(",")
        assert len(parts) == 4
        assert parts[0].strip() == "google.com"
        assert parts[1].strip() == "pub-9498518860462286"
        assert parts[2].strip() == "DIRECT"
        assert parts[3].strip() == "f08c47fec0942fa0"

    @pytest.mark.asyncio
    async def test_ads_txt_not_disallowed_in_robots(self):
        """robots.txt must not disallow /ads.txt."""
        from app.api.v1.seo import robots
        response = await robots()
        content = response.body.decode("utf-8")
        assert "Disallow: /ads.txt" not in content


# ═══════════════════════════════════════════════════════
# CANONICAL URL CONSISTENCY
# ═══════════════════════════════════════════════════════

class TestCanonicalURLConsistency:
    """Verify canonical URLs use production domain consistently."""

    def test_meta_tags_canonical_uses_production_domain(self):
        """Canonical URL must use svatantraavsar.online."""
        meta = generate_meta_tags("Test", "Desc", f"{SITE_URL}/test")
        assert meta["canonical"].startswith("https://svatantraavsar.online/")

    def test_meta_tags_no_stale_domain(self):
        """Canonical URL must not reference old domain."""
        meta = generate_meta_tags("Test", "Desc", f"{SITE_URL}/test")
        assert "indiaopportunityengine" not in meta["canonical"]

    def test_opportunity_meta_canonical(self):
        """Opportunity meta must use production domain."""
        opp = {"slug": "ssc-cgl", "name": "SSC CGL", "category_slug": "exams", "category_name": "Exams"}
        meta = generate_opportunity_meta(opp)
        assert meta["canonical"].startswith("https://svatantraavsar.online/opportunities/")

    def test_category_meta_canonical(self):
        """Category meta must use production domain."""
        meta = generate_category_meta("exams", "Exams", "Government exams")
        assert meta["canonical"] == f"{SITE_URL}/exams"

    def test_state_meta_canonical(self):
        """State meta must use production domain."""
        meta = generate_state_meta("Punjab", "Punjab opportunities")
        assert meta["canonical"].startswith("https://svatantraavsar.online/states/")

    def test_education_meta_canonical(self):
        """Education meta must use production domain."""
        meta = generate_education_meta("Graduate", "Graduate opportunities")
        assert meta["canonical"].startswith("https://svatantraavsar.online/education/")

    def test_guide_meta_canonical(self):
        """Guide meta must use production domain."""
        guide = {"slug": "test-guide", "seo_title": "Test Guide", "seo_description": "A test guide."}
        meta = generate_guide_meta(guide)
        assert meta["canonical"] == f"{SITE_URL}/guides/test-guide"
