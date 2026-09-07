# SEO & Organic Traffic Architecture

## Overview

Phase 8 establishes the SEO infrastructure that allows the platform to attract organic search traffic through search engines. Every indexable page provides genuine value — no thin programmatic pages.

## Architecture Decision

**Approach:** FastAPI serves SEO pages using Jinja2 templates for server-side rendering.

**Why:**
- Frontend is vanilla HTML/CSS/JS (no React/Next.js)
- Jinja2 integrates cleanly with FastAPI
- Server-rendered pages have proper meta tags, structured data, and canonical URLs
- Static files (homepage, onboarding, results) continue to be served as-is
- No build step required

**Components:**
- `backend/app/templates/` — Jinja2 HTML templates
- `backend/app/utils/seo.py` — Meta tag generation, structured data, breadcrumbs
- `backend/app/utils/analytics.py` — Event tracking hooks
- `backend/app/services/seo_service.py` — Page context assembly
- `backend/app/api/v1/seo.py` — SEO route handlers
- `backend/app/utils/seo_audit.py` — SEO quality audit tool

## URL Structure

| URL Pattern | Page Type | Indexable |
|-------------|-----------|-----------|
| `/` | Homepage | Yes |
| `/opportunities/<slug>` | Opportunity detail | Yes (published only) |
| `/exams` | Exams category | Yes |
| `/schemes` | Schemes category | Yes |
| `/business` | Business category | Yes |
| `/states` | States index | Yes |
| `/states/<state>` | State page | Yes |
| `/education` | Education index | Yes |
| `/education/<level>` | Education page | Yes |
| `/guides` | Guides index | Yes |
| `/guides/<slug>` | Guide detail | Yes |
| `/search?q=<query>` | Search results | **Noindex** |
| `/sitemap.xml` | Sitemap | N/A |
| `/robots.txt` | Robots | N/A |
| `/api/*` | API | N/A |

## Page Types

### 1. Opportunity Detail Page (`/opportunities/<slug>`)

Server-rendered with:
- Title, description, organization
- Eligibility information
- Important dates (opening, closing, exam)
- Benefits
- How to apply
- Official sources with links
- Verification status
- Related opportunities
- Related guides
- Breadcrumbs
- JSON-LD structured data
- Open Graph / Twitter card metadata

### 2. Category Pages (`/exams`, `/schemes`, `/business`)

Each contains:
- Introductory content
- Opportunity listing with links
- Relevant guides
- FAQ section (where applicable)
- Matching CTA

### 3. State Pages (`/states/<state>`)

Contains:
- State-specific opportunities
- Central government schemes available in the state
- Related guides

### 4. Education Pages (`/education/<level>`)

Contains:
- Opportunities matching the education level
- Related guides

### 5. Guide Pages (`/guides/<slug>`)

Informational content with:
- Structured sections
- Tables where useful
- Related opportunities
- Related guides
- Official sources disclaimer
- Last updated date

## Meta Tags

Every indexable page includes:
- `<title>` — Unique, descriptive, ≤60 chars
- `<meta name="description">` — Unique, ≤160 chars
- `<link rel="canonical">` — One canonical URL per page
- `<meta name="robots">` — index/noindex, follow/nofollow
- Open Graph tags (og:title, og:description, og:url, og:image, og:type)
- Twitter card tags

## Structured Data (JSON-LD)

| Schema Type | Used For |
|-------------|----------|
| WebSite | Homepage (with SearchAction) |
| BreadcrumbList | All pages |
| Article | Opportunity and guide pages |
| FAQPage | Category pages with FAQs |
| CollectionPage | Category pages |

## Sitemap

Dynamic sitemap at `/sitemap.xml` includes:
- Homepage
- Category pages (exams, schemes, business)
- All published opportunity pages
- Guide pages
- State pages (limited set)
- Education pages

Excludes: draft pages, rejected opportunities, admin pages, search results, user profiles.

## robots.txt

```
User-agent: *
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

Sitemap: https://svatantraavsar.online/sitemap.xml
```

## ads.txt

Served at `https://svatantraavsar.online/ads.txt` via FastAPI route in `seo.py`.

```
google.com, pub-9498518860462286, DIRECT, f08c47fec0942fa0
```

Publisher ID: `pub-9498518860462286`. Google AdSense may take time to crawl and update the dashboard status after deployment.

## Internal Linking

- Opportunity pages → related opportunities, relevant guides, category page, matching tool
- Guide pages → relevant opportunities, matching tool, related guides
- Category pages → opportunities, guides, matching
- State pages → opportunities, guides
- Education pages → opportunities, guides
- All pages → homepage, category pages, matching tool

## Content Model (Guides)

| Field | Type | Description |
|-------|------|-------------|
| slug | string | URL-friendly identifier |
| title | string | Page title |
| description | string | Brief description |
| content | text | HTML content |
| seo_title | string | SEO-optimized title |
| seo_description | string | SEO-optimized description |
| category | string | exams, schemes, business |
| state | string | State name (optional) |
| education_level | string | Education level (optional) |
| target_audience | string | Target audience |
| tags | json | Array of tags |
| status | string | draft, published, archived |
| noindex | boolean | Page-level indexation control |

## Initial Guides (5)

1. Government Exams After Graduation
2. Government Schemes for Small Businesses
3. Government Schemes in Punjab
4. Competitive Exams After B.Com
5. How to Apply for Government Schemes

## Analytics Hooks

Events tracked (structured for future integration):
- `opportunity_view` — User views opportunity page
- `official_source_click` — User clicks official source link
- `matching_started` — User starts matching
- `matching_completed` — Matching completes
- `guide_view` — User views guide page
- `category_view` — User views category page
- `state_view` — User views state page
- `education_view` — User views education page
- `search` — User performs search

## Ad Slot Preparation

Placeholder ad slots are defined in CSS but not actively served. They:
- Do not cover content
- Do not cause layout shifts
- Do not appear misleadingly like government links

## SEO Audit Tool

```bash
cd backend
python -m app.utils.seo_audit
```

Reports: missing titles, descriptions, duplicate content, missing canonical URLs, internal link issues, URL structure issues.

## Tests

```bash
cd backend
python -m pytest tests/unit/test_seo.py -v
```

48 tests covering: slug generation, meta tags, structured data, breadcrumbs, related opportunities, indexation control, sitemap entries, guide data integrity, HTML structure, analytics hooks.

## Performance

SEO pages are server-rendered on each request. For high-traffic scenarios, a caching layer (Redis) or static page generation can be added without changing the template architecture.

## What's NOT Implemented

- Google AdSense integration
- Affiliate links
- Mass page generation
- Keyword stuffing
- Fake reviews or statistics
