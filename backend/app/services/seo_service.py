"""
SEO Service — Server-side rendering for SEO pages.

Handles page generation, meta tags, structured data, and content assembly
for all SEO-friendly pages.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from app.utils.seo import (
    SITE_URL,
    generate_meta_tags,
    generate_opportunity_meta,
    generate_category_meta,
    generate_state_meta,
    generate_education_meta,
    generate_guide_meta,
    generate_website_schema,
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
)
from app.utils.analytics import (
    track_opportunity_view,
    track_category_view,
    track_state_view,
    track_education_view,
    track_guide_view,
)

# ── State and Education Data ──

INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
    "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
    "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi",
    "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
]

EDUCATION_LEVELS = {
    "10th": {"name": "10th Pass", "description": "Opportunities available after completing 10th standard."},
    "12th": {"name": "12th Pass", "description": "Opportunities available after completing 12th standard or equivalent."},
    "graduate": {"name": "Graduation", "description": "Opportunities available after completing a bachelor's degree."},
    "postgraduate": {"name": "Post Graduation", "description": "Opportunities available after completing a master's degree."},
    "bcom": {"name": "B.Com", "description": "Opportunities specifically suited for B.Com graduates."},
    "diploma": {"name": "Diploma", "description": "Opportunities available after completing a diploma program."},
    "doctorate": {"name": "Doctorate", "description": "Opportunities available after completing a doctoral degree."},
    "law": {"name": "Law", "description": "Law entrance exams, legal career opportunities, and programs for aspiring lawyers in India."},
}

CATEGORY_DESCRIPTIONS = {
    "exams": "Discover competitive government exams in India. Find eligibility criteria, important dates, and how to apply for SSC, IBPS, UPSC, RRB, and more.",
    "schemes": "Explore government schemes and subsidies available across India. Find financial assistance, health insurance, education support, and more.",
    "business": "Discover government schemes and opportunities for businesses and entrepreneurs. Find loans, subsidies, and support programs.",
}

CATEGORY_FAQS = {
    "exams": [
        {"question": "What are the main government exams after graduation?", "answer": "The main government exams after graduation include SSC CGL, IBPS PO, IBPS Clerk, UPSC Civil Services, and RRB NTPC. Each has different eligibility criteria and age limits."},
        {"question": "What is the age limit for government exams?", "answer": "Age limits vary by exam. Most exams have a minimum age of 18-21 and maximum of 28-33 years. Age relaxation is available for SC/ST/OBC categories."},
        {"question": "How do I check my eligibility for government exams?", "answer": "You can use the स्वतंत्र AVSAR matching tool to check your eligibility based on your age, education, and category."},
    ],
    "schemes": [
        {"question": "How do I find government schemes I'm eligible for?", "answer": "Use the स्वतंत्र AVSAR matching tool to discover schemes based on your profile, location, and interests."},
        {"question": "Are government schemes free to apply for?", "answer": "Most government schemes are free to apply for. Some loan schemes may require processing fees, but these are typically minimal."},
        {"question": "How do I verify if a government scheme is genuine?", "answer": "Always verify through official government websites. Look for .gov.in domains and official notifications. This platform links to official sources for verification."},
    ],
    "business": [
        {"question": "What government loans are available for small businesses?", "answer": "Major government loan schemes include Pradhan Mantri Mudra Yojana (up to ₹10 lakh), Stand-Up India (₹10 lakh to ₹1 crore), and PMEGP (up to ₹25 lakh)."},
        {"question": "Do I need a registered business to apply for schemes?", "answer": "Some schemes require a registered business, while others support aspiring entrepreneurs. Check individual scheme requirements."},
    ],
}


class SEOService:
    """Service for generating SEO page context."""

    def __init__(self, db=None):
        self.db = db

    def get_opportunity_context(
        self,
        opportunity: Dict,
        all_opportunities: Optional[List[Dict]] = None,
        guides: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """Build full SEO context for an opportunity page."""
        slug = opportunity.get("slug", "")
        category_slug = opportunity.get("category_slug", "")
        category_name = opportunity.get("category_name", "Opportunities")
        tags = opportunity.get("tags", [])

        meta = generate_opportunity_meta(opportunity)
        schema = generate_opportunity_schema(opportunity)
        breadcrumbs = get_opportunity_breadcrumbs(opportunity)
        breadcrumb_schema = generate_breadcrumb_schema(breadcrumbs)

        related = []
        if all_opportunities:
            related = get_related_opportunities(
                all_opportunities, slug, category_slug, tags, limit=5
            )

        related_guides = []
        if guides:
            related_guides = get_related_guides(
                guides, slug, category_slug, tags, limit=3
            )

        # Track view
        track_opportunity_view(slug, opportunity.get("name", ""), category_slug)

        indexable = should_index_page(
            pipeline_status=opportunity.get("pipeline_status", "published"),
            verification_status=opportunity.get("verification_status", "verified"),
            is_demo=opportunity.get("is_demo", False),
        )

        return {
            "opportunity": opportunity,
            "meta": meta,
            "schemas": [schema, breadcrumb_schema],
            "breadcrumbs": breadcrumbs,
            "related_opportunities": related,
            "related_guides": related_guides,
            "indexable": indexable,
            "site_url": SITE_URL,
            "category_slug": category_slug,
            "category_name": category_name,
            "hero_title": opportunity.get("name", ""),
            "hero_sub": f"{category_name} — {opportunity.get('source_organization', '')}",
        }

    def get_category_context(
        self,
        category_slug: str,
        opportunities: List[Dict],
        guides: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """Build full SEO context for a category page."""
        category_name = category_slug.title()
        description = CATEGORY_DESCRIPTIONS.get(
            category_slug,
            f"Discover {category_name} opportunities in India."
        )

        meta = generate_category_meta(category_slug, category_name, description)
        schema = generate_category_schema(category_name, description, f"{SITE_URL}/{category_slug}")
        breadcrumbs = get_category_breadcrumbs(category_slug, category_name)
        breadcrumb_schema = generate_breadcrumb_schema(breadcrumbs)
        faqs = CATEGORY_FAQS.get(category_slug, [])

        faq_schema = generate_faq_schema(faqs) if faqs else None

        # Related categories (all categories except the current one)
        related_categories = [
            {"slug": slug, "name": slug.title(), "description": desc}
            for slug, desc in CATEGORY_DESCRIPTIONS.items()
            if slug != category_slug
        ]

        track_category_view(category_slug, category_name)

        return {
            "category_slug": category_slug,
            "category_name": category_name,
            "description": description,
            "opportunities": opportunities,
            "guides": guides or [],
            "related_categories": related_categories,
            "meta": meta,
            "schemas": [s for s in [schema, breadcrumb_schema, faq_schema] if s],
            "breadcrumbs": breadcrumbs,
            "faqs": faqs,
            "site_url": SITE_URL,
            "hero_title": f"{category_name} Opportunities",
            "hero_sub": description,
        }

    def get_state_context(
        self,
        state_name: str,
        opportunities: List[Dict],
        guides: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """Build full SEO context for a state page."""
        description = f"Discover government schemes, exams, and business opportunities available in {state_name}. Find eligibility criteria and application details."

        meta = generate_state_meta(state_name, description)
        breadcrumbs = get_state_breadcrumbs(state_name)
        breadcrumb_schema = generate_breadcrumb_schema(breadcrumbs)

        track_state_view(state_name)

        return {
            "state_name": state_name,
            "description": description,
            "opportunities": opportunities,
            "guides": guides or [],
            "meta": meta,
            "schemas": [breadcrumb_schema],
            "breadcrumbs": breadcrumbs,
            "site_url": SITE_URL,
            "hero_title": f"Opportunities in {state_name}",
            "hero_sub": description,
        }

    def get_education_context(
        self,
        level_key: str,
        opportunities: List[Dict],
        guides: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """Build full SEO context for an education page."""
        level_info = EDUCATION_LEVELS.get(level_key, {"name": level_key.title(), "description": f"Opportunities for {level_key} candidates."})
        level_name = level_info["name"]
        description = level_info["description"]

        meta = generate_education_meta(level_name, description)
        breadcrumbs = get_education_breadcrumbs(level_name)
        breadcrumb_schema = generate_breadcrumb_schema(breadcrumbs)

        track_education_view(level_key)

        # Other education levels for cross-linking
        other_levels = [
            {"key": k, "name": v["name"]}
            for k, v in EDUCATION_LEVELS.items()
            if k != level_key
        ]

        return {
            "level_key": level_key,
            "level_name": level_name,
            "description": description,
            "opportunities": opportunities,
            "guides": guides or [],
            "other_levels": other_levels,
            "meta": meta,
            "schemas": [breadcrumb_schema],
            "breadcrumbs": breadcrumbs,
            "site_url": SITE_URL,
            "hero_title": f"Opportunities after {level_name}",
            "hero_sub": description,
        }

    def get_guide_context(
        self,
        guide: Dict,
        all_guides: Optional[List[Dict]] = None,
        opportunities: Optional[List[Dict]] = None,
    ) -> Dict[str, Any]:
        """Build full SEO context for a guide page."""
        meta = generate_guide_meta(guide)
        schema = generate_guide_schema(guide)
        breadcrumbs = get_guide_breadcrumbs(guide)
        breadcrumb_schema = generate_breadcrumb_schema(breadcrumbs)

        related_guides = []
        if all_guides:
            related_guides = get_related_guides(
                all_guides,
                guide.get("slug", ""),
                guide.get("category"),
                guide.get("tags"),
                limit=3,
            )

        track_guide_view(
            guide.get("slug", ""),
            guide.get("title", ""),
            guide.get("category"),
        )

        return {
            "guide": guide,
            "meta": meta,
            "schemas": [schema, breadcrumb_schema],
            "breadcrumbs": breadcrumbs,
            "related_guides": related_guides,
            "opportunities": opportunities or [],
            "site_url": SITE_URL,
            "hero_title": guide.get("title", ""),
            "hero_sub": guide.get("description", ""),
        }

    def get_homepage_context(self) -> Dict[str, Any]:
        """Build SEO context for homepage."""
        meta = generate_meta_tags(
            title="स्वतंत्र AVSAR — Discover India's Opportunities",
            description="Find competitive exams, government schemes, and business opportunities in India. Check eligibility, important dates, and official sources.",
            canonical_url=SITE_URL,
        )
        website_schema = generate_website_schema()
        return {
            "meta": meta,
            "schemas": [website_schema],
            "site_url": SITE_URL,
        }

    def get_search_context(self, query: str, results_count: int) -> Dict[str, Any]:
        """Build SEO context for search results page."""
        meta = generate_meta_tags(
            title=f"Search Results for '{query}'",
            description=f"Search results for '{query}' on स्वतंत्र AVSAR.",
            canonical_url=f"{SITE_URL}/search?q={query}",
            noindex=True,
        )
        return {
            "meta": meta,
            "schemas": [],
            "query": query,
            "results_count": results_count,
            "site_url": SITE_URL,
        }
