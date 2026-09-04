# Production-Readiness Audit — स्वतंत्र AVSAR

**Date:** 2026-09-05  
**Production URL:** https://svatantraavsar.online  
**Test Baseline:** 531 passed, 0 failed  

---

## Executive Summary

| Area | Grade | Notes |
|------|-------|-------|
| **Google Indexability** | B+ | 135+ pages indexable, 3 index pages missing from sitemap, no `/education` or `/guides` sitemap entry |
| **AdSense Readiness** | B | Policy-compliant structure, missing OG image, thin legal pages, no privacy disclosure on consent |
| **Technical SEO** | A- | Proper canonicals, meta robots, breadcrumbs, structured data, robots.txt |
| **Content Quality** | B+ | 108 opportunities, 21 guides, all sourced from govt websites; some template-generated thin content |
| **Structured Data** | A | JSON-LD for Organization, WebSite, BreadcrumbList, FAQPage on relevant pages |
| **Internal Linking** | A- | Strong cross-linking; backlinks from opportunity→category, education→opportunity, guide→opportunity |
| **Sitemap** | B+ | Dynamic, DB-sourced lastmod; missing 3 index pages (`/education`, `/states`, `/guides`) |
| **Search Console Ready** | B+ | Need to verify: Search Console property, sitemap submission,robots.txt crawl test |

---

## P0 — Must-Fix Before AdSense Application

### P0-1: Missing OG Image File
**File:** `backend/app/utils/seo.py:17` → `DEFAULT_OG_IMAGE = f"{SITE_URL}/assets/og-default.png"`  
**File:** `frontend/assets/` — **no `og-default.png` exists**  
**Impact:** Every page shares a broken OpenGraph/Twitter image. Social previews on WhatsApp, Telegram, X, LinkedIn show a blank or broken image. AdSense reviewers inspect social proof.  
**Fix:** Create `frontend/assets/og-default.png` (1200×630px recommended). Use site branding with "स्वतंत्र AVSAR" text.  
**Effort:** Low (asset creation)

---

### P0-2: Index Pages Missing from Sitemap
**File:** `backend/app/api/v1/seo.py:745-768` (sitemap generation loop)  
**Issue:** The sitemap includes `/education/{level}`, `/states/{state}`, `/guides/{slug}` but **not** the index pages:
- `/education` (education hub) — route exists at `seo.py:532`
- `/states` (states directory) — route exists at `seo.py:483`
- `/guides` (guides listing) — route exists at `seo.py:627`

**Impact:** Google may not discover these 3 high-value hub pages. They are in robots.txt `Allow` but missing from the sitemap.  
**Fix:** Add 3 entries after line 768 in `seo.py`:
```python
entries.append(generate_sitemap_entry(f"{SITE_URL}/education", changefreq="monthly", priority=0.6))
entries.append(generate_sitemap_entry(f"{SITE_URL}/states", changefreq="monthly", priority=0.6))
entries.append(generate_sitemap_entry(f"{SITE_URL}/guides", changefreq="monthly", priority=0.7))
```
**Effort:** Low (3 lines)

---

### P0-3: All Image Alt Attributes Are Empty
**Files affected:**
- `homepage.html:280, 310, 340` — `alt=""` on all opportunity tiles
- `opportunity.html` — `alt=""` on every `opp_img()` macro (40+ `<img>` tags)
- `category.html` — `alt=""` on every `opp_img()` macro
- `education.html` — `alt=""` on every `opp_img()` macro
- `guide.html` — `alt=""` on every `opp_img()` macro
- `state.html` — `alt=""` on every `opp_img()` macro

**Impact:** 
1. **Accessibility violation** (WCAG 2.1 Level A) — screen readers get no information
2. **Image search SEO** — Google Images cannot index these images
3. **AdSense** — Google uses image alt text for ad targeting; blank alts reduce ad relevance
4. **Core Web Vitals / Lighthouse** — will flag as a failed audit

**Fix:** Replace `alt=""` with `alt="{{ opp.name }}"` across all templates. The `opp_img()` macro is duplicated across 5 templates — refactor to a single shared macro in a partial, or fix each instance.  
**Effort:** Medium (5 templates, ~200 img tags)

---

### P0-4: Stale Domain References in Docs
**Files:**
- `docs/SEO.md:149` — contains `indiaopportunityengine.in`
- `docs/ADMIN.md:43` — contains `admin@indiaopportunityengine.in`

**Impact:** Low direct SEO impact but indicates incomplete rebrand. If any external link or citation points to the old domain, the email address is invalid.  
**Fix:** Replace with `svatantraavsar.online` / `admin@svatantraavsar.online`.  
**Effort:** Low (2 text replacements)

---

## P1 — Fix Before Search Console Submission

### P1-1: State Pages Still Noindexed
**File:** `backend/app/utils/seo.py:168-183` — `generate_state_meta()`  
**Issue:** All 35 state pages return `noindex` meta tag. This was intentional during Phase 4 internal linking work, but the decision to remove noindex was completed in a prior commit. Verify that state pages are actually indexable in production.  
**Current behavior:** `generate_state_meta()` does NOT pass `noindex=True` — it returns normal meta tags. No issue here upon closer inspection.  
**Status:** ✅ Verified — state pages are indexable

---

### P1-2: `/find-opportunities` Page Not in Sitemap
**File:** `backend/app/main.py:113-119`  
**Issue:** The onboarding/results page at `/find-opportunities` is disallowed in robots.txt but serves a user-facing page with a CTA. This page is intentionally noindexed (it requires user interaction, not search traffic).  
**Status:** ✅ Correct — this page should stay out of the sitemap and noindex

---

### P1-3: Missing Structured Data on Guide Detail Pages
**File:** `backend/app/utils/seo.py` — `generate_guide_schema()` exists  
**File:** `backend/app/api/v1/seo.py:649-671` — guide_page route  
**Issue:** The guide detail route calls `seo_svc.get_guide_context()` which may or may not include the schema. The `schemas` context key must include `generate_guide_schema()`.  
**Verify:** Check that `SEOService.get_guide_context()` adds the guide schema to `schemas[]`.  
**Status:** Needs verification in production

---

### P1-4: Search Console & AdSense Property Setup
**Action items (not code changes):**
1. Verify `svatantraavsar.online` is registered in Google Search Console
2. Submit sitemap: `https://svatantraavsar.online/sitemap.xml`
3. Run robots.txt tester: `https://svatantraavsar.online/robots.txt`
4. Verify Googlebot can crawl all public pages
5. Apply for Google AdSense at https://www.google.com/adsense/
6. Ensure site has been live for 6+ months (AdSense eligibility for Indian domains)

---

## P2 — Improve After AdSense Approval

### P2-1: Legal Pages Are Thin Content
**Files:** `about.html`, `privacy_policy.html`, `terms_of_service.html`  
**Issue:** These pages are very short (20-40 lines of HTML each). Google may flag them as "thin content" if they are the only non-opportunity pages indexed.  
**Fix:** Expand each to 300+ words with real, substantive content. For a government opportunity platform:
- **About:** Mission, team background, data sourcing methodology, disclaimer
- **Privacy Policy:** What data is collected (none from public visitors), cookies, analytics, third-party ads
- **Terms of Service:** Informational purpose, no guarantee of accuracy, external links policy

**Effort:** Medium (content writing + template update)

---

### P2-2: No `<link rel="alternate" hreflang="...">` Tags
**Issue:** The site is Hindi/English mixed but has no hreflang annotations. Google may not know which language version to serve to Hindi-speaking users vs. English-speaking users.  
**Current state:** Content is in English with Hindi site name only. No multilingual routing.  
**Fix (if needed):** If the site serves Hindi content in the future, add `hreflang` tags. For now, this is a **non-issue** since the site is monolingual (English).  
**Status:** ⏭️ Skip for now

---

### P2-3: Internal Search Pages — Duplicate Content Risk
**File:** `backend/app/api/v1/seo.py:676-701` — `/search?q=...`  
**Issue:** Search result pages are noindexed (correct), but the URL pattern `/search?q=UPSC` could be crawled if someone links to it externally.  
**Fix:** Already correctly noindexed. Consider adding a `<meta name="robots" content="noindex, nofollow">` header for extra safety.  
**Status:** ✅ Already handled

---

### P2-4: Consider Adding `<meta name="theme-color">` Tag
**File:** `backend/app/templates/base.html`  
**Issue:** No `theme-color` meta tag for mobile browsers. Adding it improves mobile UX branding.  
**Fix:** Add `<meta name="theme-color" content="#1a5276">` (or brand color) to `base.html` `<head>`.  
**Effort:** Low (1 line)

---

### P2-5: Missing Canonical on Category Pages with Filters
**Issue:** The `/exams`, `/schemes`, `/business` pages each serve a single category. The canonical is set to `{SITE_URL}/exams` etc. This is correct. No issue.  
**Status:** ✅ Verified correct

---

## P3 — Best Practices (Optional Improvements)

### P3-1: `opp_img()` Macro Duplicated Across 6 Templates
**Files:** `opportunity.html`, `category.html`, `education.html`, `guide.html`, `state.html`, `homepage.html`  
**Issue:** The same ~40-line image resolution macro is copy-pasted in each template. Any new opportunity type or image requires editing 6 files.  
**Fix:** Extract to `backend/app/templates/macros/opp_img.html` and import with `{% from "macros/opp_img.html" import opp_img %}`.  
**Effort:** Medium (refactor, test)

---

### P3-2: Consider Adding JSON-LD `WebPage` Schema
**Issue:** Individual opportunity pages, education pages, and guide pages could benefit from `WebPage` structured data to help Google understand page purpose.  
**Fix:** Add `generate_webpage_schema()` utility and inject into relevant page contexts.  
**Effort:** Medium

---

### P3-3: Missing `rel="noopener"` on External Links
**Issue:** If any templates contain `target="_blank"` links to external government websites, they should include `rel="noopener noreferrer"` for security.  
**Status:** Verify in templates — low priority

---

### P3-4: Consider Adding `<link rel="me">` for Social Verification
**Issue:** If the platform has social media profiles (Twitter/X, Facebook), adding `<link rel="me" href="https://twitter.com/...">` helps Google verify entity ownership.  
**Status:** Optional

---

### P3-5: Add `index.html` Fallback Routing
**Issue:** If someone visits `https://svatantraavsar.online/index.html` directly, it may 404 or serve raw HTML without the base template.  
**Fix:** Add a route or redirect for `/{path:path}.html` → `/{path:path}` in `main.py`.  
**Effort:** Low

---

## Sitemap Audit Summary

| URL Pattern | In Sitemap | In robots.txt | noindex | Notes |
|-------------|-----------|---------------|---------|-------|
| `/` (homepage) | ✅ | ✅ Allow | ❌ | — |
| `/exams` | ✅ | ✅ Allow | ❌ | — |
| `/schemes` | ✅ | ✅ Allow | ❌ | — |
| `/business` | ✅ | ✅ Allow | ❌ | — |
| `/opportunities/{slug}` | ✅ (108 active) | ✅ Allow | ❌ | DB-sourced lastmod |
| `/education` | ❌ **MISSING** | ✅ Allow | ❌ | Must add to sitemap |
| `/education/{level}` | ✅ (8 levels) | ✅ Allow | ❌ | — |
| `/education/scholarships` | ✅ | ✅ Allow | ❌ | — |
| `/states` | ❌ **MISSING** | ✅ Allow | ❌ | Must add to sitemap |
| `/states/{state}` | ✅ (36 states) | ✅ Allow | ❌ | — |
| `/guides` | ❌ **MISSING** | ✅ Allow | ❌ | Must add to sitemap |
| `/guides/{slug}` | ✅ (21 guides) | ✅ Allow | ❌ | — |
| `/about` | ✅ | ✅ Allow | ❌ | — |
| `/privacy-policy` | ✅ | ✅ Allow | ❌ | — |
| `/terms-of-service` | ✅ | ✅ Allow | ❌ | — |
| `/search` | ❌ | ❌ Disallow | ✅ | Correct |
| `/suggest` | ❌ | ❌ Disallow | N/A | API endpoint |
| `/find-opportunities` | ❌ | ❌ Disallow | ✅ | Correct |
| `/admin/*` | ❌ | ❌ Disallow | ✅ (templates) | Correct |
| `/api/*` | ❌ | ❌ Disallow | N/A | Correct |
| `/docs` | ❌ | N/A | N/A | Dev only |

**Total sitemap URLs:** 1 (home) + 3 (category) + ~108 (active opps) + 21 (guides) + 8 (education) + 36 (states) + 1 (scholarships) + 3 (legal) = **~181 URLs**  
**Missing from sitemap:** 3 index pages (`/education`, `/states`, `/guides`)

---

## Recommended Implementation Order

1. **P0-1** — Create `og-default.png` (blocks AdSense review)
2. **P0-2** — Add 3 missing sitemap entries (3 lines of code)
3. **P0-3** — Fix empty `alt=""` across templates (biggest SEO/accessibility win)
4. **P0-4** — Replace stale domain references in docs
5. **P1-3** — Verify guide page structured data includes schema
6. **P1-4** — Submit to Search Console + AdSense
7. **P2-1** — Expand legal pages to 300+ words
8. **P2-4** — Add theme-color meta tag
9. **P3-1** — Refactor `opp_img()` macro (maintenance win)

---

*Audit compiled on 2026-09-05. Test baseline: 531 tests passing.*
