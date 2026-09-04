"""
SEO utilities — Meta tags, structured data, breadcrumbs, slug generation.
"""

import json
import re
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Union
from urllib.parse import urljoin


# ── Constants ──

SITE_NAME = "स्वतंत्र AVSAR"
SITE_NAME_LATIN = "Svatantra Avsar"
SITE_URL = "https://svatantraavsar.online"
DEFAULT_OG_IMAGE = f"{SITE_URL}/frontend/assets/og-default.png"


# ── Slug Generation ──

def generate_slug(text: str) -> str:
    """Generate a URL-friendly slug from text."""
    text = text.lower().strip()
    text = text.replace("/", " ").replace("&", " and ")
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    text = text.strip("-")
    return text


# ── Meta Tags ──

def generate_meta_tags(
    title: str,
    description: str,
    canonical_url: str,
    og_image: Optional[str] = None,
    og_type: str = "website",
    noindex: bool = False,
    nofollow: bool = False,
) -> Dict[str, str]:
    """Generate meta tag dictionary for a page."""
    robots_directives = []
    if noindex:
        robots_directives.append("noindex")
        if not nofollow:
            robots_directives.append("follow")
    if nofollow:
        robots_directives.append("nofollow")
    robots = ", ".join(robots_directives) if robots_directives else "index, follow"

    full_title = f"{title} — {SITE_NAME}" if SITE_NAME not in title else title

    return {
        "title": full_title,
        "description": description,
        "canonical": canonical_url,
        "robots": robots,
        "og_title": title,
        "og_description": description,
        "og_url": canonical_url,
        "og_image": og_image or DEFAULT_OG_IMAGE,
        "og_type": og_type,
        "og_site_name": SITE_NAME,
        "twitter_card": "summary_large_image",
        "twitter_title": title,
        "twitter_description": description,
        "twitter_image": og_image or DEFAULT_OG_IMAGE,
    }


def generate_opportunity_meta(opp: Dict, site_url: str = SITE_URL) -> Dict[str, str]:
    """Generate meta tags for an opportunity page."""
    name = opp.get("name", "Opportunity")
    description = opp.get("description", f"Details about {name}")
    slug = opp.get("slug", "opportunity")
    canonical_url = f"{site_url}/opportunities/{slug}"

    # Truncate description for meta (max 160 chars)
    if len(description) > 160:
        description = description[:157] + "..."

    org = opp.get("source_organization", "")
    title = f"{name}" if org and org.lower() in name.lower() else f"{name} — {org}"

    return generate_meta_tags(
        title=title,
        description=description,
        canonical_url=canonical_url,
        og_type="article",
    )


def generate_category_meta(
    category_slug: str,
    category_name: str,
    description: str,
    site_url: str = SITE_URL,
) -> Dict[str, str]:
    """Generate meta tags for a category page."""
    canonical_url = f"{site_url}/{category_slug}"
    return generate_meta_tags(
        title=f"{category_name} — Government Opportunities in India",
        description=description,
        canonical_url=canonical_url,
    )


def generate_state_meta(
    state_name: str,
    description: str,
    site_url: str = SITE_URL,
) -> Dict[str, str]:
    """Generate meta tags for a state page."""
    slug = generate_slug(state_name)
    canonical_url = f"{site_url}/states/{slug}"
    return generate_meta_tags(
        title=f"Government Opportunities in {state_name}",
        description=description,
        canonical_url=canonical_url,
        noindex=False,
    )


def generate_education_meta(
    level_name: str,
    description: str,
    site_url: str = SITE_URL,
) -> Dict[str, str]:
    """Generate meta tags for an education page."""
    slug = generate_slug(level_name)
    canonical_url = f"{site_url}/education/{slug}"
    return generate_meta_tags(
        title=f"Opportunities after {level_name} — स्वतंत्र AVSAR",
        description=description,
        canonical_url=canonical_url,
    )


def generate_guide_meta(guide: Dict, site_url: str = SITE_URL) -> Dict[str, str]:
    """Generate meta tags for a guide page."""
    title = guide.get("seo_title") or guide.get("title", "Guide")
    description = guide.get("seo_description") or guide.get("description", "")
    slug = guide.get("slug", "guide")
    canonical_url = f"{site_url}/guides/{slug}"

    if len(description) > 160:
        description = description[:157] + "..."

    return generate_meta_tags(
        title=title,
        description=description,
        canonical_url=canonical_url,
        og_type="article",
    )


# ── Structured Data (JSON-LD) ──

def generate_website_schema(site_url: str = SITE_URL) -> Dict:
    """Generate WebSite structured data."""
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "url": site_url,
        "description": "Discover competitive exams, government schemes, and business opportunities in India.",
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{site_url}/search?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
    }


def generate_organization_schema(site_url: str = SITE_URL) -> Dict:
    """Generate Organization structured data."""
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": SITE_NAME,
        "url": site_url,
        "logo": f"{site_url}/static/images/favicon.png",
        "description": "India's comprehensive platform for discovering competitive exams, government schemes, and business opportunities.",
    }


def generate_breadcrumb_schema(items: List[Dict[str, str]], site_url: str = SITE_URL) -> Dict:
    """Generate BreadcrumbList structured data.

    Args:
        items: List of {"name": str, "url": str} dicts, from parent to child.
    """
    breadcrumbs = []
    for i, item in enumerate(items):
        entry = {
            "@type": "ListItem",
            "position": i + 1,
            "name": item["name"],
        }
        if "url" in item:
            entry["item"] = item["url"] if item["url"].startswith("http") else f"{site_url}{item['url']}"
        breadcrumbs.append(entry)

    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": breadcrumbs,
    }


def generate_opportunity_schema(opp: Dict, site_url: str = SITE_URL) -> Dict:
    """Generate structured data for an opportunity page."""
    slug = opp.get("slug", "")
    url = f"{site_url}/opportunities/{slug}"

    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": opp.get("name", ""),
        "description": opp.get("description", ""),
        "url": url,
        "publisher": {
            "@type": "Organization",
            "name": SITE_NAME,
            "url": site_url,
        },
    }

    if opp.get("source_organization"):
        schema["author"] = {
            "@type": "Organization",
            "name": opp["source_organization"],
        }

    if opp.get("application_closing_date"):
        schema["dateModified"] = opp["application_closing_date"].isoformat() if isinstance(opp["application_closing_date"], date) else str(opp["application_closing_date"])

    if opp.get("last_verified_date"):
        schema["datePublished"] = opp["last_verified_date"].isoformat() if isinstance(opp["last_verified_date"], date) else str(opp["last_verified_date"])

    return schema


def generate_faq_schema(faqs: List[Dict[str, str]]) -> Dict:
    """Generate FAQPage structured data.

    Args:
        faqs: List of {"question": str, "answer": str} dicts.
    """
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": faq["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": faq["answer"],
                },
            }
            for faq in faqs
        ],
    }


def generate_category_schema(
    category_name: str,
    description: str,
    url: str,
) -> Dict:
    """Generate structured data for a category page."""
    return {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": category_name,
        "description": description,
        "url": url,
    }


def generate_guide_schema(guide: Dict, site_url: str = SITE_URL) -> Dict:
    """Generate structured data for a guide page."""
    slug = guide.get("slug", "")
    url = f"{site_url}/guides/{slug}"

    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": guide.get("title", ""),
        "description": guide.get("description", ""),
        "url": url,
        "publisher": {
            "@type": "Organization",
            "name": SITE_NAME,
            "url": site_url,
        },
    }

    if guide.get("updated_at"):
        schema["dateModified"] = guide["updated_at"].isoformat() if isinstance(guide["updated_at"], datetime) else str(guide["updated_at"])

    return schema


# ── Breadcrumbs ──

def get_opportunity_breadcrumbs(opp: Dict, site_url: str = SITE_URL) -> List[Dict]:
    """Get breadcrumb items for an opportunity page."""
    cat_slug = opp.get("category_slug", "opportunities")
    cat_name = opp.get("category_name", "Opportunities").title()
    name = opp.get("name", "Opportunity")

    return [
        {"name": "Home", "url": "/"},
        {"name": cat_name, "url": f"/{cat_slug}"},
        {"name": name},
    ]


def get_category_breadcrumbs(category_slug: str, category_name: str) -> List[Dict]:
    """Get breadcrumb items for a category page."""
    return [
        {"name": "Home", "url": "/"},
        {"name": category_name},
    ]


def get_state_breadcrumbs(state_name: str) -> List[Dict]:
    """Get breadcrumb items for a state page."""
    slug = generate_slug(state_name)
    return [
        {"name": "Home", "url": "/"},
        {"name": "States", "url": "/states"},
        {"name": state_name},
    ]


def get_education_breadcrumbs(level_name: str) -> List[Dict]:
    """Get breadcrumb items for an education page."""
    slug = generate_slug(level_name)
    return [
        {"name": "Home", "url": "/"},
        {"name": "Education", "url": "/education"},
        {"name": level_name},
    ]


def get_guide_breadcrumbs(guide: Dict) -> List[Dict]:
    """Get breadcrumb items for a guide page."""
    return [
        {"name": "Home", "url": "/"},
        {"name": "Guides", "url": "/guides"},
        {"name": guide.get("title", "Guide")},
    ]


# ── Internal Linking ──

def get_related_opportunities(
    opportunities: List[Dict],
    current_slug: str,
    category_slug: Optional[str] = None,
    tags: Optional[List[str]] = None,
    limit: int = 5,
) -> List[Dict]:
    """Get related opportunities based on category, tags, and state."""
    scored = []
    for opp in opportunities:
        if opp.get("slug") == current_slug:
            continue

        score = 0
        # Same category
        if category_slug and opp.get("category_slug") == category_slug:
            score += 3
        # Shared tags
        if tags and opp.get("tags"):
            shared = len(set(tags) & set(opp["tags"]))
            score += shared
        # Same state
        if tags and "state" in tags:
            score += 1

        if score > 0:
            scored.append((score, opp))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [opp for _, opp in scored[:limit]]


def get_related_guides(
    guides: List[Dict],
    current_slug: str,
    category: Optional[str] = None,
    tags: Optional[List[str]] = None,
    limit: int = 3,
) -> List[Dict]:
    """Get related guides based on category and tags."""
    scored = []
    for guide in guides:
        if guide.get("slug") == current_slug:
            continue

        score = 0
        if category and guide.get("category") == category:
            score += 2
        if tags and guide.get("tags"):
            shared = len(set(tags) & set(guide["tags"]))
            score += shared

        if score > 0:
            scored.append((score, guide))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [g for _, g in scored[:limit]]


# ── Indexation Control ──

def should_index_page(
    pipeline_status: str = "published",
    verification_status: str = "verified",
    is_demo: bool = False,
    noindex: bool = False,
) -> bool:
    """Determine if a page should be indexable."""
    if noindex:
        return False
    if pipeline_status not in ("published",):
        return False
    if is_demo:
        return False
    return True


def get_robots_directive(indexable: bool) -> str:
    """Get robots directive string."""
    if indexable:
        return "index, follow"
    return "noindex, follow"


# ── Sitemap Helpers ──

def generate_sitemap_entry(
    url: str,
    lastmod: Optional[Union[date, datetime]] = None,
    changefreq: str = "weekly",
    priority: float = 0.7,
) -> Dict[str, Any]:
    """Generate a sitemap entry."""
    entry = {"url": url, "changefreq": changefreq, "priority": priority}
    if lastmod:
        if isinstance(lastmod, datetime):
            entry["lastmod"] = lastmod.strftime("%Y-%m-%dT%H:%M:%S+00:00")
        elif isinstance(lastmod, date):
            entry["lastmod"] = lastmod.isoformat()
        else:
            entry["lastmod"] = str(lastmod)
    return entry
