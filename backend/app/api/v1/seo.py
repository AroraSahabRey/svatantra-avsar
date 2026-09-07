"""
SEO Routes — Server-side rendered pages for search engine indexing.

Handles:
- Opportunity detail pages
- Category landing pages
- State landing pages
- Education landing pages
- Guide pages
- Sitemap
- robots.txt
- Search results (noindex)
"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, PlainTextResponse, JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from jinja2 import Environment, FileSystemLoader

from app.core.user_auth import COOKIE_NAME, USER_TOKEN_PREFIX
from app.core.auth import decode_access_token

from app.utils.seo import (
    SITE_URL,
    generate_sitemap_entry,
    generate_slug,
    generate_website_schema,
    generate_organization_schema,
)
from app.services.seo_service import (
    SEOService,
    INDIAN_STATES,
    EDUCATION_LEVELS,
    CATEGORY_DESCRIPTIONS,
)
from app.utils.seed_guides import INITIAL_GUIDES
from app.utils.real_data import REAL_OPPORTUNITIES
from app.utils.analytics import track_search

router = APIRouter()


@router.get("/suggest")
async def suggest(q: str = "", limit: int = 6):
    """Lightweight autocomplete suggestions."""
    if len(q) < 1:
        return []
    all_opps = [_demo_opp_to_dict(o) for o in REAL_OPPORTUNITIES]
    pattern = q.lower()
    results = []
    cat_labels = {
        "exams": "Competitive Exams",
        "schemes": "Government Schemes",
        "business": "Business Opportunities",
    }
    for opp in all_opps:
        name = (opp.get("name") or "").lower()
        org = (opp.get("source_organization") or "").lower()
        cat = (opp.get("category_name") or "").lower()
        if pattern in name or pattern in org:
            results.append({
                "name": opp["name"],
                "slug": opp["slug"],
                "category": cat,
                "category_label": cat_labels.get(cat, cat.title()),
            })
            if len(results) >= limit:
                break
    return results

# ── Jinja2 Setup ──

import os
templates_dir = os.path.join(os.path.dirname(__file__), "..", "..", "templates")
jinja_env = Environment(
    loader=FileSystemLoader(templates_dir),
    autoescape=True,
)


def _resolve_auth(request) -> dict:
    """Resolve auth state from session cookie for template rendering."""
    is_authenticated = False
    try:
        token = request.cookies.get(COOKIE_NAME)
        if token:
            payload = decode_access_token(token)
            sub = payload.get("sub", "")
            if sub.startswith(USER_TOKEN_PREFIX):
                is_authenticated = True
    except Exception:
        pass
    return {"is_authenticated": is_authenticated}


def render_template(template_name: str, context: dict) -> str:
    """Render a Jinja2 template with context."""
    request = context.get("request")
    if request:
        context.update(_resolve_auth(request))
    template = jinja_env.get_template(template_name)
    return template.render(**context)


# ── Helpers ──

def _opp_to_dict(opp) -> dict:
    """Convert an Opportunity model to a dict for templates."""
    if isinstance(opp, dict):
        return opp
    return {
        "id": str(opp.id),
        "name": opp.name,
        "slug": opp.slug,
        "description": opp.description,
        "full_description": opp.full_description,
        "type": opp.type,
        "scope": opp.scope,
        "status": opp.status,
        "source_organization": opp.source_organization,
        "official_website_url": opp.official_website_url,
        "application_url": opp.application_url,
        "application_opening_date": opp.application_opening_date,
        "application_closing_date": opp.application_closing_date,
        "exam_date": opp.exam_date,
        "target_beneficiaries": opp.target_beneficiaries,
        "benefits": opp.benefits,
        "required_documents": opp.required_documents,
        "application_process": opp.application_process,
        "verification_status": opp.verification_status,
        "pipeline_status": opp.pipeline_status,
        "last_verified_date": opp.last_verified_date,
        "is_demo": opp.is_demo,
        "tags": opp.tags or [],
        "category_slug": opp.category.slug if opp.category else "",
        "category_name": opp.category.name if opp.category else "",
        "official_sources": [
            {"label": s.label, "url": s.url, "type": s.type, "is_primary": s.is_primary}
            for s in (opp.official_sources or [])
        ],
        "image_url": _get_opp_image(opp.slug or ""),
    }


def _demo_opp_to_dict(opp: dict) -> dict:
    """Convert a demo opportunity dict to template format."""
    slug = generate_slug(opp.get("name", ""))
    return {
        "name": opp.get("name", ""),
        "slug": slug,
        "description": opp.get("description", ""),
        "full_description": opp.get("full_description", ""),
        "type": opp.get("type", ""),
        "scope": opp.get("scope", "national"),
        "status": opp.get("status", "active"),
        "source_organization": opp.get("source_organization", ""),
        "official_website_url": opp.get("official_website_url", ""),
        "application_url": opp.get("application_url", ""),
        "application_opening_date": opp.get("application_opening_date"),
        "application_closing_date": opp.get("application_closing_date"),
        "exam_date": opp.get("exam_date"),
        "target_beneficiaries": opp.get("target_beneficiaries", ""),
        "benefits": opp.get("benefits", ""),
        "required_documents": opp.get("required_documents", []),
        "application_process": opp.get("application_process", ""),
        "verification_status": "verified",
        "pipeline_status": "published",
        "last_verified_date": opp.get("last_verified_date"),
        "is_demo": True,
        "tags": opp.get("tags", []),
        "category_slug": opp.get("category", ""),
        "category_name": opp.get("category", "").title(),
        "official_sources": opp.get("official_sources", []),
        "image_url": _get_opp_image(slug),
    }


def _get_opp_image(slug: str) -> str:
    """Map a slug to its best-matching image."""
    s = slug.lower()
    mappings = [
        (['upsc-'], '/frontend/assets/images/opp/upsc-real.png'),
        (['ssc-cgl', 'ssc-combined-graduate', 'ssc-chsl', 'ssc-multi', 'ssc-'], '/frontend/assets/images/opp/ssc-real.svg'),
        (['ibps-po', 'ibps-clerk', 'ibps-'], '/frontend/assets/images/opp/ibps-real.png'),
        (['rrb-ntpc', 'rrb-group', 'rrb-'], '/frontend/assets/images/opp/rrb-real.svg'),
        (['delhi-police'], '/frontend/assets/images/opp/delhi-police-real.png'),
        (['neet-ug', 'neet-'], '/frontend/assets/images/opp/neet-real.png'),
        (['jee-main', 'jee-'], '/frontend/assets/images/opp/neet-real.png'),
        (['gate-'], '/frontend/assets/images/opp/neet-real.png'),
        (['cat-', 'common-admission-test'], '/frontend/assets/images/opp/neet-real.png'),
        (['clat-'], '/frontend/assets/images/opp/clat-real.png'),
        (['csir-', 'ugc-net', 'nta-ugc', 'ugc-'], '/frontend/assets/images/opp/csir-net-real.png'),
        (['nid-', 'nift-', 'design-', 'ceed-', 'uceed-'], '/frontend/assets/images/opp/nid-real.png'),
        (['nda-', 'cds-', 'afc-', 'defence-', 'defense-'], '/frontend/assets/images/opp/upsc-real.png'),
        (['ctet-', 'teacher-'], '/frontend/assets/images/opp/neet-real.png'),
        (['cuet-', 'university-'], '/frontend/assets/images/opp/neet-real.png'),
        (['ailet-'], '/frontend/assets/images/opp/clat-real.png'),
        (['ntse-', 'kvp-'], '/frontend/assets/images/opp/neet-real.png'),
        (['cms-', 'medical-services'], '/frontend/assets/images/opp/neet-real.png'),
        (['iss-'], '/frontend/assets/images/opp/neet-real.png'),
        (['pm-kisan', 'kisan-'], '/frontend/assets/images/opp/pmkisan.jpg'),
        (['mudra'], '/frontend/assets/images/opp/mudra-real.png'),
        (['stand-up', 'standup'], '/frontend/assets/images/opp/startup-real.png'),
        (['jan-dhan'], '/frontend/assets/images/opp/digital-real.png'),
        (['ayushman', 'pmjay', 'pm-jay'], '/frontend/assets/images/opp/pmjay.svg'),
        (['svanidhi', 'street-vendor'], '/frontend/assets/images/opp/pmujjwala-real.png'),
        (['fasal', 'bima', 'crop'], '/frontend/assets/images/opp/fasal-bima-real.svg'),
        (['kcc-', 'kisan-credit'], '/frontend/assets/images/opp/pmkisan.jpg'),
        (['pension', 'atal-pension'], '/frontend/assets/images/opp/digital-real.png'),
        (['sukanya'], '/frontend/assets/images/opp/sukanya-samriddhi-real.svg'),
        (['digital-india', 'land-records'], '/frontend/assets/images/opp/digital-real.png'),
        (['ration', 'one-nation'], '/frontend/assets/images/opp/digital-real.png'),
        (['swachh', 'clean-ganga', 'ganga'], '/frontend/assets/images/opp/swachh-bharat-gramin-real.svg'),
        (['sbm-', 'urban-'], '/frontend/assets/images/opp/sbm-urban-real.png'),
        (['matsya', 'fisheries'], '/frontend/assets/images/opp/matsya-sampada-real.svg'),
        (['msme', 'udyam', 'enterprise', 'pmegp', 'employment-generation', 'ramp-raising', 'msme-performance', 'icici-bank-cgf'], '/frontend/assets/images/opp/msme-real.svg'),
        (['cgtmse', 'credit-guarantee'], '/frontend/assets/images/opp/cgtmse-real.png'),
        (['make-in-india'], '/frontend/assets/images/opp/startup-real.png'),
        (['nsic-', 'small-industries'], '/frontend/assets/images/opp/nsic-real.png'),
        (['gem-', 'government-e-market'], '/frontend/assets/images/opp/gem-real.svg'),
        (['pmfme', 'food-processing'], '/frontend/assets/images/opp/msme-real.png'),
        (['enam-', 'agriculture-market'], '/frontend/assets/images/opp/enam-real.svg'),
        (['skill-', 'kaushal', 'pmkvy', 'pm-vishwakarma'], '/frontend/assets/images/opp/skill-india-real.svg'),
        (['agriculture-', 'krishi'], '/frontend/assets/images/opp/pmkisan.jpg'),
        (['awas', 'housing', 'pmay'], '/frontend/assets/images/opp/pmawas-real.png'),
        (['beti', 'padhao'], '/frontend/assets/images/opp/pmujjwala-real.png'),
        (['nrlm', 'livelihood', 'aajeevika'], '/frontend/assets/images/opp/pmujjwala-real.png'),
        (['nsap', 'social-assistance', 'ujjwala', 'matru', 'vandana', 'pmmvy', 'adarsh'], '/frontend/assets/images/opp/pmujjwala-real.png'),
        (['pmksy', 'sinchayee'], '/frontend/assets/images/opp/pmkisan.jpg'),
        (['nfsa', 'food-security'], '/frontend/assets/images/opp/digital-real.png'),
        (['mgnrega', 'nrega'], '/frontend/assets/images/opp/pmujjwala-real.png'),
        (['nsp-', 'scholarship'], '/frontend/assets/images/opp/digital-real.png'),
        (['pmjjby', 'jyoti'], '/frontend/assets/images/opp/digital-real.png'),
        (['pmsby', 'suraksha'], '/frontend/assets/images/opp/digital-real.png'),
        (['pmgkay', 'garib'], '/frontend/assets/images/opp/digital-real.png'),
        (['fssai'], '/frontend/assets/images/opp/fssai-real.svg'),
        (['gst-'], '/frontend/assets/images/opp/digital-real.png'),
        (['gepl', 'green-energy'], '/frontend/assets/images/opp/digital-real.png'),
        (['niti-'], '/frontend/assets/images/opp/niti-aayog-real.svg'),
        (['nhm-', 'health-mission'], '/frontend/assets/images/opp/pmujjwala-real.png'),
    ]
    for keywords, img in mappings:
        for kw in keywords:
            if kw in s:
                return img
    return '/frontend/assets/images/opp/digital-real.png'


def _demo_opps_by_category(category: str) -> list:
    """Get demo opportunities filtered by category."""
    return [_demo_opp_to_dict(o) for o in REAL_OPPORTUNITIES if o.get("category") == category]


def _demo_opps_all() -> list:
    """Get all demo opportunities."""
    return [_demo_opp_to_dict(o) for o in REAL_OPPORTUNITIES]


# ── Homepage (Content-First, DB-backed) ──

@router.get("/", response_class=HTMLResponse)
async def homepage(request: Request):
    """Content-first homepage with real data from the database."""
    from sqlalchemy import select, func
    from sqlalchemy.orm import selectinload
    from app.core.database import async_session_factory
    from app.models import Opportunity, OpportunityCategory
    from app.services.deadline_service import classify_deadline, get_today_ist
    from app.utils.seo import generate_meta_tags

    async with async_session_factory() as db:
        # Category counts
        cat_counts = {}
        for slug in ["exams", "schemes", "business"]:
            result = await db.execute(
                select(func.count(Opportunity.id))
                .join(OpportunityCategory)
                .where(OpportunityCategory.slug == slug)
                .where(Opportunity.is_demo == False)
            )
            cat_counts[slug] = result.scalar() or 0

        # Featured opportunities (up to 6)
        result = await db.execute(
            select(Opportunity)
            .options(selectinload(Opportunity.category), selectinload(Opportunity.official_sources))
            .where(Opportunity.is_demo == False)
            .where(Opportunity.status == "active")
            .order_by(Opportunity.is_featured.desc(), Opportunity.created_at.desc())
            .limit(6)
        )
        featured = [_opp_to_dict(o) for o in result.scalars().all()]

        # Closing soon (active with closing_date in future, within 30 days)
        today = get_today_ist()
        from datetime import timedelta
        result = await db.execute(
            select(Opportunity)
            .options(selectinload(Opportunity.category), selectinload(Opportunity.official_sources))
            .where(Opportunity.is_demo == False)
            .where(Opportunity.status == "active")
            .where(Opportunity.application_closing_date != None)
            .where(Opportunity.application_closing_date >= today)
            .where(Opportunity.application_closing_date <= today + timedelta(days=30))
            .order_by(Opportunity.application_closing_date.asc())
            .limit(8)
        )
        closing_soon_raw = result.scalars().all()
        closing_soon = []
        for o in closing_soon_raw:
            d = classify_deadline(
                opening_date=o.application_opening_date,
                closing_date=o.application_closing_date,
                exam_date=o.exam_date,
            )
            opp_dict = _opp_to_dict(o)
            opp_dict["deadline"] = d
            closing_soon.append(opp_dict)

        # Popular / recent (latest 12 active)
        result = await db.execute(
            select(Opportunity)
            .options(selectinload(Opportunity.category), selectinload(Opportunity.official_sources))
            .where(Opportunity.is_demo == False)
            .where(Opportunity.status == "active")
            .order_by(Opportunity.created_at.desc())
            .limit(12)
        )
        popular = [_opp_to_dict(o) for o in result.scalars().all()]

        # By category (top 4 per category)
        by_category = {}
        for slug in ["exams", "schemes", "business"]:
            result = await db.execute(
                select(Opportunity)
                .options(selectinload(Opportunity.category), selectinload(Opportunity.official_sources))
                .join(OpportunityCategory)
                .where(OpportunityCategory.slug == slug)
                .where(Opportunity.is_demo == False)
                .where(Opportunity.status == "active")
                .order_by(Opportunity.is_featured.desc(), Opportunity.created_at.desc())
                .limit(4)
            )
            by_category[slug] = [_opp_to_dict(o) for o in result.scalars().all()]

    # Guides (featured, up to 6 for homepage display)
    guides = [
        {
            "title": g["title"],
            "slug": g["slug"],
            "description": g.get("description", ""),
            "category": g.get("category", ""),
        }
        for g in INITIAL_GUIDES
        if g.get("is_featured", False)
    ][:6]

    # States list (major states for display)
    major_states = [
        "Andhra Pradesh", "Bihar", "Delhi", "Gujarat", "Haryana",
        "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Punjab",
        "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh", "West Bengal",
    ]

    # Education levels for display
    edu_levels = [
        {"key": "10th", "name": "10th Pass", "icon": "📚"},
        {"key": "12th", "name": "12th Pass", "icon": "🎓"},
        {"key": "graduate", "name": "Graduate", "icon": "🏛️"},
        {"key": "postgraduate", "name": "Post Graduate", "icon": "📋"},
        {"key": "diploma", "name": "Diploma", "icon": "🔧"},
        {"key": "doctorate", "name": "Doctorate", "icon": "🔬"},
    ]

    context = {
        "request": request,
        "meta": generate_meta_tags(
            title="स्वतंत्र AVSAR — Discover India's Opportunities",
            description="Discover competitive exams, government schemes, and business opportunities matched to your profile.",
            canonical_url=SITE_URL,
        ),
        "schemas": [generate_website_schema(), generate_organization_schema()],
        "breadcrumbs": [{"name": "Home", "url": "/"}],
        "site_url": SITE_URL,
        "featured": featured,
        "latest": featured,
        "exams": by_category.get("exams", []),
        "schemes": by_category.get("schemes", []),
        "business": by_category.get("business", []),
        "closing_soon": closing_soon,
        "guides": guides[:6],
        "states": major_states,
        "education": edu_levels,
        "total_opportunities": sum(cat_counts.values()),
    }

    html = render_template("homepage.html", context)
    return HTMLResponse(content=html)


# ── Opportunity Detail Page ──

@router.get("/opportunities/{slug}", response_class=HTMLResponse)
async def opportunity_page(request: Request, slug: str, db: AsyncSession = Depends(get_db)):
    """Server-rendered opportunity detail page for SEO."""
    from app.services.opportunity_service import OpportunityService

    # Query the database for the opportunity by slug
    opp_svc = OpportunityService(db)
    orm_opp = await opp_svc.get_opportunity_by_slug(slug)

    if orm_opp:
        opp = _opp_to_dict(orm_opp)
    else:
        # Fallback: check REAL_OPPORTUNITIES for demo/detail compatibility
        all_demo = _demo_opps_all()
        opp = next((o for o in all_demo if o["slug"] == slug), None)

    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    # Build related opportunities list from database for related sidebar
    opp_svc2 = OpportunityService(db)
    related_orm, _ = await opp_svc2.get_opportunities(
        category_slug=opp.get("category_slug", ""),
        per_page=10,
        is_demo=False,
    )
    all_related = [_opp_to_dict(o) for o in related_orm]

    seo_svc = SEOService()
    context = seo_svc.get_opportunity_context(
        opp, all_opportunities=all_related, guides=INITIAL_GUIDES
    )
    context["request"] = request

    html = render_template("opportunity.html", context)
    return HTMLResponse(content=html)


# ── Category Pages ──

@router.get("/exams", response_class=HTMLResponse)
async def exams_page(request: Request):
    """Exams category landing page."""
    opps = _demo_opps_by_category("exams")
    seo_svc = SEOService()
    context = seo_svc.get_category_context("exams", opps, INITIAL_GUIDES)
    context["request"] = request
    html = render_template("category.html", context)
    return HTMLResponse(content=html)


@router.get("/schemes", response_class=HTMLResponse)
async def schemes_page(request: Request):
    """Schemes category landing page."""
    opps = _demo_opps_by_category("schemes")
    seo_svc = SEOService()
    context = seo_svc.get_category_context("schemes", opps, INITIAL_GUIDES)
    context["request"] = request
    html = render_template("category.html", context)
    return HTMLResponse(content=html)


@router.get("/business", response_class=HTMLResponse)
async def business_page(request: Request):
    """Business category landing page."""
    opps = _demo_opps_by_category("business")
    seo_svc = SEOService()
    context = seo_svc.get_category_context("business", opps, INITIAL_GUIDES)
    context["request"] = request
    html = render_template("category.html", context)
    return HTMLResponse(content=html)


# ── State Pages ──

@router.get("/states", response_class=HTMLResponse)
async def states_index(request: Request):
    """States index page."""
    from app.utils.seo import generate_meta_tags
    meta = generate_meta_tags(
        title="Government Opportunities by State",
        description="Find government schemes, exams, and business opportunities available in your state.",
        canonical_url=f"{SITE_URL}/states",
    )
    context = {
        "meta": meta,
        "schemas": [],
        "breadcrumbs": [{"name": "Home", "url": "/"}, {"name": "States"}],
        "states": INDIAN_STATES,
        "site_url": SITE_URL,
        "request": request,
    }
    html = render_template("states_index.html", context)
    return HTMLResponse(content=html)


@router.get("/states/{state}", response_class=HTMLResponse)
async def state_page(request: Request, state: str):
    """State landing page."""
    # Find matching state name
    state_name = state.replace("-", " ").title()
    matched = next((s for s in INDIAN_STATES if s.lower() == state_name.lower()), None)
    if matched:
        state_name = matched

    # Filter opportunities by state — only show state-specific or state-tagged opps
    all_demo = _demo_opps_all()
    state_opps = [
        o for o in all_demo
        if o.get("scope") == "state"
        or state_name.lower() in str(o.get("tags", [])).lower()
        or state_name.lower() in o.get("description", "").lower()
        or state_name.lower() in o.get("name", "").lower()
    ]

    seo_svc = SEOService()
    context = seo_svc.get_state_context(state_name, state_opps, INITIAL_GUIDES)
    context["request"] = request
    html = render_template("state.html", context)
    return HTMLResponse(content=html)


# ── Education Pages ──

@router.get("/education", response_class=HTMLResponse)
async def education_index(request: Request):
    """Education levels index page."""
    from app.utils.seo import generate_meta_tags
    meta = generate_meta_tags(
        title="Opportunities by Education Level",
        description="Find government exams, schemes, and business opportunities based on your education level.",
        canonical_url=f"{SITE_URL}/education",
    )
    context = {
        "meta": meta,
        "schemas": [],
        "breadcrumbs": [{"name": "Home", "url": "/"}, {"name": "Education"}],
        "levels": EDUCATION_LEVELS,
        "site_url": SITE_URL,
        "request": request,
    }
    html = render_template("education_index.html", context)
    return HTMLResponse(content=html)


@router.get("/education/{level}", response_class=HTMLResponse)
async def education_page(request: Request, level: str):
    """Education-specific landing page."""
    level_info = EDUCATION_LEVELS.get(level)
    if not level_info:
        raise HTTPException(status_code=404, detail="Education level not found")

    # Filter opportunities that match this education level
    all_demo = _demo_opps_all()
    level_opps = []
    for opp in all_demo:
        # Simple matching: check if education level appears in tags or description
        tags_str = " ".join(opp.get("tags", [])).lower()
        desc_str = opp.get("description", "").lower()
        if level.lower() in tags_str or level.lower() in desc_str or "graduate" in tags_str:
            level_opps.append(opp)

    seo_svc = SEOService()
    context = seo_svc.get_education_context(level, level_opps, INITIAL_GUIDES)
    context["request"] = request
    html = render_template("education.html", context)
    return HTMLResponse(content=html)


@router.get("/education/scholarships", response_class=HTMLResponse)
async def scholarships_hub(request: Request):
    """Scholarships hub page — dedicated scholarships landing page."""
    from app.utils.seo import generate_meta_tags

    # Filter scholarship-related opportunities
    all_demo = _demo_opps_all()
    scholarship_opps = [
        o for o in all_demo
        if any(w in o.get("name", "").lower() or w in " ".join(o.get("tags", [])).lower() or w in o.get("description", "").lower()
               for w in ["scholarship", "nsp", "post matric", "aicte", "fellowship"])
    ]

    meta = generate_meta_tags(
        title="Government Scholarships in India — Complete Guide",
        description="Find all government scholarships available in India. Check eligibility, application process, and deadlines for NSP, Post Matric, Central Sector, and AICTE scholarships.",
        canonical_url=f"{SITE_URL}/education/scholarships",
    )

    # Related guides
    scholarship_guides = [
        g for g in INITIAL_GUIDES
        if "scholarship" in g.get("slug", "") or "student" in g.get("slug", "")
    ]

    context = {
        "request": request,
        "meta": meta,
        "schemas": [],
        "breadcrumbs": [
            {"name": "Home", "url": "/"},
            {"name": "Education", "url": "/education"},
            {"name": "Scholarships"},
        ],
        "level_key": "scholarships",
        "level_name": "Scholarships",
        "description": "Explore government scholarships available for students across India. Find eligibility criteria, application portals, and deadlines.",
        "opportunities": scholarship_opps,
        "guides": scholarship_guides,
        "other_levels": [{"key": k, "name": v["name"]} for k, v in EDUCATION_LEVELS.items()],
        "site_url": SITE_URL,
        "hero_title": "Government Scholarships in India",
        "hero_sub": "Find scholarships, fellowships, and financial aid for students at every education level.",
    }
    html = render_template("education.html", context)
    return HTMLResponse(content=html)


# ── Guide Pages ──

@router.get("/guides", response_class=HTMLResponse)
async def guides_index(request: Request):
    """Guides index page."""
    from app.utils.seo import generate_meta_tags
    meta = generate_meta_tags(
        title="Guides — स्वतंत्र AVSAR",
        description="Comprehensive guides on government exams, schemes, and business opportunities in India.",
        canonical_url=f"{SITE_URL}/guides",
    )
    published_guides = [g for g in INITIAL_GUIDES if g.get("status", "published") == "published"]
    context = {
        "meta": meta,
        "schemas": [],
        "breadcrumbs": [{"name": "Home", "url": "/"}, {"name": "Guides"}],
        "guides": published_guides,
        "site_url": SITE_URL,
        "request": request,
    }
    html = render_template("guides_index.html", context)
    return HTMLResponse(content=html)


@router.get("/guides/{slug}", response_class=HTMLResponse)
async def guide_page(request: Request, slug: str):
    """Guide detail page."""
    guide = next((g for g in INITIAL_GUIDES if g["slug"] == slug), None)
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found")

    # Find related opportunities based on guide category/tags
    all_demo = _demo_opps_all()
    guide_tags = guide.get("tags", [])
    related_opps = [
        o for o in all_demo
        if o.get("category") == guide.get("category")
        or any(t in guide_tags for t in o.get("tags", []))
    ][:5]

    seo_svc = SEOService()
    context = seo_svc.get_guide_context(
        guide, all_guides=INITIAL_GUIDES, opportunities=related_opps
    )
    context["request"] = request
    html = render_template("guide.html", context)
    return HTMLResponse(content=html)


# ── Search (noindex) ──

@router.get("/search", response_class=HTMLResponse)
async def search_page(request: Request, q: str = ""):
    """Search results page — noindex for SEO."""
    if not q:
        return HTMLResponse(content="<html><body><p>Enter a search query.</p><p><a href='/'>Back to home</a></p></body></html>")

    # Simple demo search
    all_demo = _demo_opps_all()
    results = [
        o for o in all_demo
        if q.lower() in o.get("name", "").lower()
        or q.lower() in o.get("description", "").lower()
    ]

    track_search(q, len(results))

    from app.utils.seo import generate_meta_tags
    meta = generate_meta_tags(
        title=f"Search Results for '{q}'",
        description=f"Search results for '{q}' on स्वतंत्र AVSAR.",
        canonical_url=f"{SITE_URL}/search?q={q}",
        noindex=True,
    )

    html = render_template("search.html", {"meta": meta, "query": q, "results": results})
    return HTMLResponse(content=html)


# ── Sitemap ──

@router.get("/sitemap.xml", response_class=PlainTextResponse)
async def sitemap():
    """Dynamic XML sitemap."""
    from sqlalchemy import select
    from app.core.database import async_session_factory
    from app.models import Opportunity

    entries = []

    # Homepage
    entries.append(generate_sitemap_entry(SITE_URL, changefreq="daily", priority=1.0))

    # Category pages
    for cat in ["exams", "schemes", "business"]:
        entries.append(generate_sitemap_entry(f"{SITE_URL}/{cat}", changefreq="weekly", priority=0.8))

    # Opportunity pages — query DB for accurate updated_at timestamps
    async with async_session_factory() as db:
        result = await db.execute(
            select(Opportunity.slug, Opportunity.updated_at)
            .where(Opportunity.is_demo == False)
            .where(Opportunity.status == "active")
        )
        for slug, updated_at in result.all():
            entries.append(generate_sitemap_entry(
                f"{SITE_URL}/opportunities/{slug}",
                lastmod=updated_at,
                changefreq="weekly",
                priority=0.9,
            ))

    # Guide pages
    for guide in INITIAL_GUIDES:
        entries.append(generate_sitemap_entry(
            f"{SITE_URL}/guides/{guide['slug']}",
            changefreq="monthly",
            priority=0.7,
        ))

    # Education pages
    for level in EDUCATION_LEVELS:
        entries.append(generate_sitemap_entry(
            f"{SITE_URL}/education/{level}",
            changefreq="monthly",
            priority=0.6,
        ))

    # State pages
    for state in INDIAN_STATES:
        slug = state.lower().replace(" ", "-")
        entries.append(generate_sitemap_entry(
            f"{SITE_URL}/states/{slug}",
            changefreq="monthly",
            priority=0.6,
        ))

    # Hub index pages
    entries.append(generate_sitemap_entry(f"{SITE_URL}/education", changefreq="monthly", priority=0.6))
    entries.append(generate_sitemap_entry(f"{SITE_URL}/states", changefreq="monthly", priority=0.6))
    entries.append(generate_sitemap_entry(f"{SITE_URL}/guides", changefreq="monthly", priority=0.7))

    # Scholarships hub
    entries.append(generate_sitemap_entry(f"{SITE_URL}/education/scholarships", changefreq="monthly", priority=0.6))

    # Legal pages
    entries.append(generate_sitemap_entry(f"{SITE_URL}/about", changefreq="yearly", priority=0.3))
    entries.append(generate_sitemap_entry(f"{SITE_URL}/privacy-policy", changefreq="yearly", priority=0.2))
    entries.append(generate_sitemap_entry(f"{SITE_URL}/terms-of-service", changefreq="yearly", priority=0.2))

    # Build XML
    xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>']
    xml_parts.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    for entry in entries:
        xml_parts.append("  <url>")
        xml_parts.append(f"    <loc>{entry['url']}</loc>")
        if "lastmod" in entry:
            xml_parts.append(f"    <lastmod>{entry['lastmod']}</lastmod>")
        xml_parts.append(f"    <changefreq>{entry['changefreq']}</changefreq>")
        xml_parts.append(f"    <priority>{entry['priority']}</priority>")
        xml_parts.append("  </url>")
    xml_parts.append("</urlset>")

    return PlainTextResponse(
        content="\n".join(xml_parts),
        media_type="application/xml",
    )


# ── Robots.txt ──

@router.get("/robots.txt", response_class=PlainTextResponse)
async def robots():
    """Dynamic robots.txt."""
    content = f"""User-agent: *
Allow: /
Allow: /opportunities/
Allow: /exams
Allow: /schemes
Allow: /business
Allow: /states/
Allow: /education/
Allow: /guides/
Allow: /sitemap.xml

Disallow: /api/
Disallow: /admin/
Disallow: /internal/
Disallow: /profile/
Disallow: /private/
Disallow: /search?
Disallow: /suggest
Disallow: /find-opportunities

Sitemap: {SITE_URL}/sitemap.xml
"""
    return PlainTextResponse(content=content, media_type="text/plain")


# ── Ads.txt ──

@router.get("/ads.txt", response_class=PlainTextResponse)
async def ads_txt():
    """Ads.txt for authorized digital sellers (Google AdSense)."""
    content = "google.com, pub-9498518860462286, DIRECT, f08c47fec0942fa0\n"
    return PlainTextResponse(content=content, media_type="text/plain")


# ── Legal Pages ──

@router.get("/about", response_class=HTMLResponse)
async def about_page(request: Request):
    """About page."""
    from app.utils.seo import generate_meta_tags
    meta = generate_meta_tags(
        title="About स्वतंत्र AVSAR",
        description="Learn about स्वतंत्र AVSAR — an independent informational platform helping citizens discover government opportunities across India.",
        canonical_url=f"{SITE_URL}/about",
    )
    context = {
        "request": request,
        "meta": meta,
        "schemas": [],
        "breadcrumbs": [{"name": "Home", "url": "/"}, {"name": "About"}],
        "site_url": SITE_URL,
    }
    html = render_template("about.html", context)
    return HTMLResponse(content=html)


@router.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_policy_page(request: Request):
    """Privacy policy page."""
    from app.utils.seo import generate_meta_tags
    meta = generate_meta_tags(
        title="Privacy Policy — स्वतंत्र AVSAR",
        description="Privacy policy for the स्वतंत्र AVSAR platform. Learn how we handle your data.",
        canonical_url=f"{SITE_URL}/privacy-policy",
    )
    context = {
        "request": request,
        "meta": meta,
        "schemas": [],
        "breadcrumbs": [{"name": "Home", "url": "/"}, {"name": "Privacy Policy"}],
        "site_url": SITE_URL,
    }
    html = render_template("privacy_policy.html", context)
    return HTMLResponse(content=html)


@router.get("/terms-of-service", response_class=HTMLResponse)
async def terms_of_service_page(request: Request):
    """Terms of service page."""
    from app.utils.seo import generate_meta_tags
    meta = generate_meta_tags(
        title="Terms of Service — स्वतंत्र AVSAR",
        description="Terms of service for the स्वतंत्र AVSAR platform.",
        canonical_url=f"{SITE_URL}/terms-of-service",
    )
    context = {
        "request": request,
        "meta": meta,
        "schemas": [],
        "breadcrumbs": [{"name": "Home", "url": "/"}, {"name": "Terms of Service"}],
        "site_url": SITE_URL,
    }
    html = render_template("terms_of_service.html", context)
    return HTMLResponse(content=html)
