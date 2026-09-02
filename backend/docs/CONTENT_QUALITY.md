# Content Quality & Data Production Readiness

## Overview

Phase 8.5 establishes content quality standards, data integrity validation, and production readiness checks for all opportunities and guides on the स्वतंत्र AVSAR platform.

## Audit Commands

### Content Audit
```bash
python -m app.utils.content_audit
```
Checks all opportunities and guides for:
- Required fields (name, description, category, official URL, tags)
- Official source validation (URLs, labels, types, primary source)
- Date safety (valid ISO format, no unreasonable future dates)
- Internal link integrity (no broken links in guides)
- Demo data safety (no demo items in production data)
- Guide content quality (headings, links, disclaimers, matching tool links)

### SEO Audit
```bash
python -m app.utils.seo_audit
```
Checks:
- Meta tag presence and length
- Canonical URL validity
- Structured data presence
- Internal linking coverage
- Sitemap and robots.txt correctness

### Data Quality Report
```bash
python -m app.utils.data_quality
```
Checks:
- Required fields populated
- Official sources present and valid
- Date formats correct
- Verification status appropriate

## Current Scores

| Audit | Score | Critical | Warnings | Info |
|-------|-------|----------|----------|------|
| Content | 70/100 | 0 | 30 | 1 |
| SEO | 90/100 | 0 | 0 | 10 |
| Data Quality | 100/100 | 0 | 0 | 0 |

## Content Audit Details

### Warnings (30)
All 30 warnings are **missing application_url** across opportunities. This is expected because:
- Government exam portals (SSC, IBPS, UPSC, RRB, NTA) use centralized application portals that change frequently
- Hardcoding application URLs risks broken links
- Users are directed to the official website URL instead, which always links to the current application portal

### Info (1)
Missing `benefits` or `target_beneficiaries` fields on some opportunities. These are supplementary fields and do not affect eligibility matching.

## Production Readiness Tests

Location: `tests/unit/test_production_readiness.py`

42 tests covering:
- Opportunity field completeness (8 tests)
- Official source validation (7 tests)
- Date safety (2 tests)
- Guide content requirements (7 tests)
- Internal linking integrity (3 tests)
- Public/internal data separation (3 tests)
- Demo data safety (2 tests)
- Indexation control (5 tests)
- SEO metadata generation (2 tests)
- Category and slug consistency (3 tests)

Run with:
```bash
python -m pytest tests/unit/test_production_readiness.py -v
```

## Data Integrity Rules

### Opportunity Fields
Every opportunity MUST have:
- `name` — Official name of the opportunity
- `category` — One of: `exams`, `schemes`, `business`
- `description` — Meaningful description (20+ characters)
- `source_organization` — Official issuing body
- `official_website_url` — Valid HTTP/HTTPS URL
- `status` — Current status string
- `tags` — Non-empty list of relevant tags

### Official Sources
Every opportunity MUST have at least one official source with:
- `url` — Valid HTTP/HTTPS URL (no spaces)
- `label` — Human-readable label
- `type` — One of: `website`, `notification`, `application`, `portal`
- Exactly one source marked as `is_primary: true`

### Dates
- All dates must be valid ISO format (YYYY-MM-DD)
- No dates more than 2 years in the future
- Unknown dates should be omitted (not set to fake values)

### Internal Linking
- All guide links to `/opportunities/<slug>` must match a real opportunity slug
- At least 50% of opportunities should be linked from at least one guide
- Guide-to-guide links must reference existing guide slugs

### Slug Generation
- Slugs are URL-friendly (lowercase, hyphens, no special characters)
- `/` is converted to `-` (e.g., "Officer/Management" → "officer-management")
- `&` is converted to "and"
- Multiple consecutive hyphens are collapsed
- Slugs are unique across all opportunities

## Demo Data Safety

- Demo opportunities are NEVER included in `REAL_OPPORTUNITIES`
- Demo opportunities are excluded from sitemap.xml
- Demo pages have `noindex` meta tag
- Demo opportunities are excluded from search API
- Production readiness tests verify no demo items in public data

## Content Standards for Guides

Every guide MUST have:
- Unique slug
- Title and description
- HTML content with subheadings (<h2>, <h3>)
- At least one internal link to an opportunity page
- At least one link to the matching tool (`find-opportunities`)
- Disclaimer or verification note
- Non-empty content
