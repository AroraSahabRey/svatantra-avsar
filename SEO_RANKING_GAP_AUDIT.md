# SEO Ranking Gap Audit — स्वतंत्र AVSAR

**Date:** 2026-09-04
**Domain:** https://svatantraavsar.online
**Status:** Technical SEO foundation complete. Content and ranking gaps identified below.

---

## A. Current SEO Architecture

### Page Types and Indexation Status

| Page Type | URL Pattern | Robots | In Sitemap | Content Depth |
|-----------|-------------|--------|------------|---------------|
| Homepage | `/` | index, follow | Yes (p=1.0) | Very Substantial |
| Category (×3) | `/exams`, `/schemes`, `/business` | index, follow | Yes (p=0.8) | Moderate |
| Opportunity (×~100 DB) | `/opportunities/{slug}` | index, follow* | Yes (p=0.9) | Very Substantial |
| Guide (×21) | `/guides/{slug}` | index, follow | Yes (p=0.7) | Very Substantial |
| Education Index | `/education` | index, follow | Yes (p=0.5) | Thin |
| Education Detail (×8) | `/education/{level}` | index, follow | Yes (p=0.6) | Moderate |
| States Index | `/states` | index, follow | Yes (p=0.5) | Thin |
| State Detail (×36) | `/states/{state}` | index, follow | Yes (p=0.6) | Moderate (state-filtered) |
| Guides Index | `/guides` | index, follow | Yes (p=0.5) | Thin |
| Search | `/search?q=` | **noindex, follow** | No | Functional |
| Find Opportunities | `/find-opportunities` | **noindex, nofollow** | No | Interactive Tool |
| Scholarships Hub | `/education/scholarships` | index, follow | Yes (p=0.6) | Moderate |
| About | `/about` | index, follow | Yes (p=0.3) | Thin |
| Privacy Policy | `/privacy-policy` | index, follow | Yes (p=0.2) | Thin |
| Terms of Service | `/terms-of-service` | index, follow | Yes (p=0.2) | Thin |

*Opportunity pages indexed only if `pipeline_status=published`, `verification_status=verified`, `is_demo=False`.

### Structured Data Coverage

| Page Type | Schema Types |
|-----------|-------------|
| Homepage | WebSite (with SearchAction), Organization |
| Category | CollectionPage, BreadcrumbList, FAQPage |
| Opportunity | Article, BreadcrumbList |
| Guide | Article, BreadcrumbList |
| Education | BreadcrumbList |
| States Index | None |
| State Detail | BreadcrumbList |

### Navigation Architecture → ~~RESOLVED~~

**Navbar:** Home, Exams, Schemes, Business, Education, States, Guides, Find Opportunities (CTA)
**Footer:** Home, Exams, Schemes, Business, Education, States, Guides, Find Opportunities

---

## B. Existing Content Inventory

### Real Opportunities in Database: 74 total

| Category | Count | Notable Items |
|----------|-------|---------------|
| Exams | 32 | SSC CGL, IBPS PO, IBPS Clerk, UPSC CSE, RRB NTPC, RRB Group D, UPSC ESE, SSC CHSL, UGC NET, NDA, CDS, AFCAT, CTET, GATE, CAT, CLAT, NID, NEET-UG, JEE Main, CSIR-UGC NET, CMS, ISS, IPMAT, NIFT, **AILET**, CUET, CEED, Delhi Police Constable |
| Schemes | 41 | PM-KISAN, Mudra, Stand-Up India, Jan Dhan, Ayushman Bharat, PM-SVANidhi, PMFBY, KCC, Atal Pension, Sukanya Samriddhi, Swachh Bharat, PMAY, PMKVY, MGNREGA, NSP, PM Vishwakarma, NHM, PMMVY |
| Business | 27 | MSME Registration, PMEGP, CGTMSE, Make in India, GeM, PMFME, eNAM, FSSAI, GST Registration, Startup India Seed Fund, ZED, RAMP |
| **Total** | **74** | 2 discontinued (NTSE, KVPY), 2 state-specific (Delhi Police, Shop & Establishment) |

### Demo Opportunities: 9 (all `is_demo=True`, not indexed)

### Guides: 21 total

| # | Slug | Category | Topic | Search Intent Target |
|---|------|----------|-------|---------------------|
| 1 | `government-exams-after-graduation` | exams | SSC, IBPS, UPSC, RRB for graduates | "government exams after graduation" |
| 2 | `government-schemes-for-small-businesses` | business | Mudra, Stand-Up India, PMEGP, PMFME, MSME | "government schemes for small business" |
| 3 | `government-schemes-in-punjab` | schemes | Central schemes for Punjab residents | "government schemes in Punjab" |
| 4 | `competitive-exams-after-bcom` | exams | Banking, SSC, UPSC for B.Com graduates | "competitive exams after B.Com" |
| 5 | `how-to-apply-for-government-schemes` | schemes | Step-by-step application process | "how to apply for government schemes" |
| 6 | `government-exams-after-12th` | exams | SSC CHSL, RRB NTPC, NDA for 12th pass | "government exams after 12th" |
| 7 | `government-schemes-for-farmers` | schemes | PM-KISAN, PMFBY, KCC, PMKSY | "government schemes for farmers" |
| 8 | `government-schemes-for-women` | schemes | Sukanya, Beti Bachao, Stand-Up India, PMMVY | "government schemes for women" |
| 9 | `how-to-check-government-scheme-eligibility` | schemes | Eligibility factors and matching tool | "check government scheme eligibility" |
| 10 | `starting-a-business-with-government-support` | business | Udyam, MUDRA, PMEGP, Startup India, CGTMSE | "start business with government support" |
| 11 | `competitive-exams-after-engineering` | exams | GATE, ESE, UPSC, IBPS, SSC for engineers | "competitive exams after engineering" |
| 12 | `government-schemes-for-students` | schemes | NSP, Post Matric Scholarship, PMKVY | "government schemes for students" |
| 13 | `law-entrance-exams-in-india` | exams | CLAT, AILET for law aspirants | "law entrance exams India" |
| 14 | `medical-entrance-exams-in-india` | exams | NEET-UG, CMS for medical aspirants | "medical entrance exams India" |
| 15 | `engineering-entrance-exams-in-india` | exams | JEE Main, GATE for engineers | "engineering entrance exams India" |
| 16 | `defence-exams-in-india` | exams | NDA, CDS, AFCAT for defence aspirants | "defence exams after 12th" |
| 17 | `government-scholarships-in-india` | schemes | NSP, Post Matric, Central Sector, AICTE | "government scholarships India" |
| 18 | `banking-exams-in-india` | exams | IBPS PO, IBPS Clerk, SSC CGL | "banking exams after graduation" |
| 19 | `teaching-exams-in-india` | exams | CTET, KVS, DSSSB | "teaching exams India" |
| 20 | `government-jobs-for-women-in-india` | exams | Women-specific career pathways, schemes | "government jobs for women" |
| 21 | `government-internships-and-fellowships-in-india` | schemes | Skill development, research fellowships | "government internships India" |

**Guide category breakdown:** 11 exams, 8 schemes, 2 business

### Education Levels: 8

10th, 12th, Graduate, Postgraduate, B.Com, Diploma, Doctorate, Law

### States/UTs: 36

All 28 states + 8 union territories defined. Individual pages exist but are noindexed.

---

## C. Topic Clusters

### Current Clusters (what exists)

```
CLUSTER 1: Government Exams
├── /exams (category hub)
├── /guides/government-exams-after-graduation
├── /guides/government-exams-after-12th
├── /guides/competitive-exams-after-bcom
├── /guides/competitive-exams-after-engineering
├── /education/graduate (partial)
├── /education/12th (partial)
└── ~32 opportunity detail pages

CLUSTER 2: Government Schemes
├── /schemes (category hub)
├── /guides/government-schemes-for-small-businesses
├── /guides/government-schemes-for-farmers
├── /guides/government-schemes-for-women
├── /guides/government-schemes-for-students
├── /guides/government-schemes-in-punjab
├── /guides/how-to-apply-for-government-schemes
├── /guides/how-to-check-government-scheme-eligibility
└── ~41 opportunity detail pages

CLUSTER 3: Business/Entrepreneurship
├── /business (category hub)
├── /guides/government-schemes-for-small-businesses
├── /guides/starting-a-business-with-government-support
└── ~27 opportunity detail pages

CLUSTER 4: Law Entrance Exams (FRAGILE)
├── /opportunities/all-india-law-entrance-test-ailet-2026
├── /opportunities/common-law-admission-test-clat-2026
└── (NO guide, NO education page, NO cross-links)
```

### Missing Clusters (high-value gaps)

```
MISSING: Law Entrance Exams
MISSING: Medical Entrance Exams (NEET, AIIMS)
MISSING: Engineering Entrance Exams (JEE, BITSAT)
MISSING: Defence Exams (NDA, CDS, AFCAT, Indian Army/Navy/Air Force)
MISSING: Scholarships (dedicated cluster)
MISSING: Internships & Fellowships
MISSING: Government Jobs by State
MISSING: Government Jobs for Women
MISSING: Government Jobs After BA/BSc/BCA/BBA/MBA
MISSING: Banking Exams (dedicated cluster)
MISSING: Teaching Exams (CTET, KVS, DSSSB)
MISSING: PG Entrance Exams (CAT, GATE, NET, CUET PG)
```

---

## D. Search-Intent Gaps

### The "AILET 2026" Problem — Detailed Analysis

**Current state:** The AILET 2026 opportunity exists in the database as an opportunity detail page (`/opportunities/all-india-law-entrance-test-ailet-2026`). However:

1. **No dedicated guide** for law entrance exams exists. CLAT and AILET are orphaned opportunity pages with no supporting content.
2. **No "law" or "legal" topic cluster.** There is no `/education` page for law, no guide targeting "law entrance exams", no cross-linking from other pages to AILET/CLAT.
3. **No content hub** that would signal topical authority for "law entrance exams in India" to Google.
4. **The opportunity page alone cannot rank** for "AILET 2026" because it lacks the depth, internal links, and supporting content that Google expects for competitive queries.

**What a competitor ranking for "AILET 2026" would have:**
- A comprehensive guide covering AILET eligibility, syllabus, pattern, preparation tips
- Related pages for CLAT, LSAT, other law exams
- Internal links from "law entrance exams" hub page
- FAQ schema with law-specific questions
- Comparison tables (AILET vs CLAT vs LSAT)

**Svatantra AVSAR has none of this.**

### Broader Search-Intent Gaps

| Search Query Category | Example Queries | Current Coverage | Gap Severity |
|----------------------|-----------------|------------------|-------------|
| Law entrance exams | "AILET 2026", "CLAT 2026", "law entrance exams India" | 2 orphaned opportunity pages | **CRITICAL** |
| Medical entrance | "NEET 2026", "medical entrance exams India" | 1 orphaned opportunity page | **HIGH** |
| Engineering entrance | "JEE Main 2026", "engineering entrance exams" | 1 orphaned opportunity page | **HIGH** |
| Defence exams | "NDA exam 2026", "defence exams after 12th" | 3 opportunity pages (NDA, CDS, AFCAT), no guide | **HIGH** |
| Banking exams | "IBPS PO 2026", "banking exams after graduation" | Opportunity pages exist, guide mentions banking but no dedicated banking guide | **MEDIUM** |
| Teaching exams | "CTET 2026", "teaching exams India" | 1 opportunity page, no guide | **MEDIUM** |
| PG entrance | "CAT 2026", "GATE 2026", "UGC NET 2026" | Opportunity pages exist, no dedicated guides | **MEDIUM** |
| Scholarships | "government scholarships for students", "NSP scholarship" | Mentioned in student schemes guide, no dedicated scholarship page | **HIGH** |
| Internships | "government internships India", "student internships" | Nothing | **MEDIUM** |
| Fellowships | "research fellowships India", "teaching fellowships" | Nothing | **LOW** |
| Jobs by state | "government jobs in Maharashtra", "schemes in Tamil Nadu" | State pages exist but noindexed | **HIGH** |
| Jobs for women | "government jobs for women", "exams for women" | Schemes guide exists, no exams guide for women | **MEDIUM** |
| Jobs after specific degree | "government jobs after BA", "after BSc", "after BCA" | Only after-graduation, after-B.Com, after-engineering, after-12th | **MEDIUM** |

---

## E. Existing Page Improvement Opportunities

### E1. Title Tag Duplication ~~Issue~~ → ~~RESOLVED~~ (was false positive)

**Status:** The `SITE_NAME not in title` check in `generate_meta_tags()` already prevents duplication. Verified by runtime test — no duplication occurs. This was likely from before the brand rename commit.

### E2. State Pages Noindexed → ~~RESOLVED~~

**Status:** State page filtering fixed to show only state-specific opportunities. noindex removed. State pages added to sitemap. Pages now show relevant content instead of being near-duplicates.

### E3. No Visible Breadcrumbs → ~~RESOLVED~~

**Status:** Visible breadcrumb `<nav>` added to `base.html`. Renders from `breadcrumbs` context variable on all pages.

### E4. /states and /education Orphaned from Navigation → ~~RESOLVED~~

**Status:** Added to desktop nav, mobile nav, and footer in `base.html`.

### E5. Category Pages Don't Cross-Link → ~~RESOLVED~~

**Status:** Added "Explore Other Categories" section to `category.html`. Each category page links to the other two.

### E6. Homepage Doesn't Link to Guides → ~~RESOLVED~~

**Status:** Added "Popular Guides" section to `homepage.html`. Shows top 6 featured guides.

### E7. Opportunity Pages Lack Category Backlinks → ~~RESOLVED~~

**Status:** Added "Browse more [Category]" link to `opportunity.html`. Links back to parent category page.

### E8. Guide Content Links to `/find-opportunities.html`

**Status:** Inconsistency exists but both URLs work. Low priority.

### E9. Education Matching Logic Is Weak

**Issue:** Education pages match opportunities by simple string inclusion in tags/description (e.g., if "graduate" appears in tags). This produces inaccurate results.

**Impact:** Medium. Users searching "opportunities after 12th" may see irrelevant results.

---

## F. New Pages We Should Create

### P0 — Must Create (directly addresses current ranking failure)

#### F1. Law Entrance Exams Guide
- **Suggested URL:** `/guides/law-entrance-exams-in-india`
- **Page type:** Guide (informational)
- **Primary search intent:** Informational — "law entrance exams in India 2026", "AILET 2026", "CLAT 2026"
- **Secondary intents:** "AILET vs CLAT", "how to prepare for law entrance exams", "eligibility for law entrance exams"
- **Existing opportunities to link:** AILET 2026, CLAT 2026, CUET UG (for law)
- **Existing guides to link:** government-exams-after-12th, government-exams-after-graduation
- **Why useful:** Law aspirants need a single authoritative page covering all law entrance exams, eligibility, dates, syllabus, and preparation strategy. Currently no such page exists anywhere on the site.
- **Priority: P0**

#### F2. Law Entrance Exams Category/Hub Page
- **Suggested URL:** `/education/law` or `/exams/law-entrance`
- **Page type:** Education detail or sub-category
- **Primary search intent:** Navigational — hub for all law-related opportunities
- **Secondary intents:** "law exams after 12th", "law exams after graduation"
- **Existing opportunities to link:** AILET, CLAT, CUET UG
- **Existing guides to link:** law-entrance-exams-in-india (new), government-exams-after-12th
- **Why useful:** Creates a topical cluster hub that signals authority for law-related queries to Google.
- **Priority: P0**

### P1 — Should Create (high-value content gaps)

#### F3. Medical Entrance Exams Guide
- **Suggested URL:** `/guides/medical-entrance-exams-in-india`
- **Page type:** Guide
- **Primary search intent:** "medical entrance exams India", "NEET 2026", "how to become a doctor in India"
- **Secondary intents:** "NEET vs AIIMS", "medical courses after 12th"
- **Existing opportunities to link:** NEET-UG 2026, Combined Medical Services
- **Existing guides to link:** government-exams-after-12th
- **Why useful:** NEET is one of the most searched exams in India. No dedicated guide exists.
- **Priority: P1**

#### F4. Engineering Entrance Exams Guide
- **Suggested URL:** `/guides/engineering-entrance-exams-in-india`
- **Page type:** Guide
- **Primary search intent:** "engineering entrance exams India", "JEE Main 2026", "how to get into IIT"
- **Secondary intents:** "JEE vs BITSAT vs VITEEE", "engineering courses after 12th"
- **Existing opportunities to link:** JEE Main 2026, GATE 2026
- **Existing guides to link:** competitive-exams-after-engineering, government-exams-after-12th
- **Why useful:** JEE Main is one of India's biggest exams. No dedicated guide exists.
- **Priority: P1**

#### F5. Defence Exams Guide
- **Suggested URL:** `/guides/defence-exams-in-india`
- **Page type:** Guide
- **Primary search intent:** "defence exams after 12th", "NDA 2026", "CDS 2026", "AFCAT 2026"
- **Secondary intents:** "how to join Indian Army/Navy/Air Force", "defence exams after graduation"
- **Existing opportunities to link:** NDA, CDS, AFCAT
- **Existing guides to link:** government-exams-after-12th, government-exams-after-graduation
- **Why useful:** Defence exams are a massive search category. Three opportunity pages exist but have no supporting guide content.
- **Priority: P1**

#### F6. Scholarships Guide
- **Suggested URL:** `/guides/government-scholarships-in-india`
- **Page type:** Guide
- **Primary search intent:** "government scholarships India", "scholarships for students", "NSP scholarship 2026"
- **Secondary intents:** "scholarships for SC/ST", "scholarships for girls", "post matric scholarship"
- **Existing opportunities to link:** NSP, Post Matric Scholarship, Central Sector Scholarship, AICTE Scholarship
- **Existing guides to link:** government-schemes-for-students, government-schemes-for-women
- **Why useful:** Scholarships are one of the most searched education-related topics. Currently only briefly mentioned in the student schemes guide.
- **Priority: P1**

#### F7. Banking Exams Guide
- **Suggested URL:** `/guides/banking-exams-in-india`
- **Page type:** Guide
- **Primary search intent:** "banking exams after graduation", "IBPS PO 2026", "SBI PO 2026"
- **Secondary intents:** "banking exam syllabus", "IBPS vs SBI", "banking exams after B.Com"
- **Existing opportunities to link:** IBPS PO, IBPS Clerk, SSC CGL (banking overlap)
- **Existing guides to link:** government-exams-after-graduation, competitive-exams-after-bcom
- **Why useful:** Banking exams are the most popular government exam category after UPSC. The current "after graduation" guide mentions banking but doesn't go deep.
- **Priority: P1**

#### F8. Teaching Exams Guide
- **Suggested URL:** `/guides/teaching-exams-in-india`
- **Page type:** Guide
- **Primary search intent:** "teaching exams India", "CTET 2026", "how to become a government teacher"
- **Secondary intents:** "CTET vs KVS vs DSSSB", "B.Ed eligibility for teaching"
- **Existing opportunities to link:** CTET 2026
- **Existing guides to link:** government-exams-after-graduation
- **Why useful:** Teaching is a major career aspiration. CTET exists as an opportunity but has no guide.
- **Priority: P1**

### P2 — Nice to Have (future expansion)

#### F9. Government Jobs for Women Guide
- **Suggested URL:** `/guides/government-jobs-for-women-in-india`
- **Page type:** Guide
- **Primary search intent:** "government jobs for women", "exams for women in India"
- **Secondary intents:** "women-only government schemes", "reserved seats for women in exams"
- **Existing opportunities to link:** Stand-Up India, Sukanya Samriddhi, plus exam pages
- **Existing guides to link:** government-schemes-for-women, government-exams-after-graduation
- **Why useful:** Women-specific career guidance is a high-engagement topic. The existing "schemes for women" guide covers financial schemes but not exam/career pathways.
- **Priority: P2**

#### F10. Scholarships Hub Page
- **Suggested URL:** `/education/scholarships`
- **Page type:** Education detail (new category)
- **Primary search intent:** "government scholarships for [education level]"
- **Secondary intents:** "scholarship eligibility", "how to apply for scholarships"
- **Existing opportunities to link:** NSP, Post Matric, Central Sector, AICTE
- **Existing guides to link:** government-scholarships-in-india, government-schemes-for-students
- **Why useful:** Creates a topical cluster for scholarships, similar to how education levels work.
- **Priority: P2**

#### F11. Internships & Fellowships Guide
- **Suggested URL:** `/guides/government-internships-and-fellowships-in-india`
- **Page type:** Guide
- **Primary search intent:** "government internships India", "research fellowships India"
- **Secondary intents:** "student internships government", "DRDO internships", "LISbon fellowship"
- **Existing opportunities to link:** (would need new opportunity data)
- **Existing guides to link:** government-schemes-for-students
- **Why useful:** Expands coverage into a new content vertical. Currently zero content in this area.
- **Priority: P2**

#### F12. State-Specific Scheme Guides (expand from Punjab model)
- **Suggested URL:** `/guides/government-schemes-in-maharashtra`, `/guides/government-schemes-in-uttar-pradesh`, etc.
- **Page type:** Guide (replicable template)
- **Primary search intent:** "government schemes in [state]"
- **Secondary intents:** "[state] government jobs", "state-specific scholarships"
- **Existing opportunities to link:** National schemes available in that state
- **Existing guides to link:** government-schemes-in-punjab (template), how-to-apply-for-government-schemes
- **Why useful:** The Punjab guide proves the model works. State-specific queries have strong local intent.
- **Priority: P2** (requires state-specific opportunity data to be meaningful)

---

## G. Internal-Linking Opportunities

### G1. Add Visible Breadcrumbs to All Templates → ~~RESOLVED~~

**Status:** Visible breadcrumb `<nav>` added to `base.html`.

### G2. Add /states and /education to Navigation → ~~RESOLVED~~

**Status:** Added to desktop nav, mobile nav, and footer in `base.html`.

### G3. Add Guide Links to Homepage Body → ~~RESOLVED~~

**Status:** "Popular Guides" section added to `homepage.html`. Shows top 6 featured guides.

### G4. Add Category Cross-Links → ~~RESOLVED~~

**Status:** "Explore Other Categories" section added to `category.html`. Each category links to the other two.

### G5. Add Category Backlinks from Opportunity Pages → ~~RESOLVED~~

**Status:** "Browse more [Category]" link added to `opportunity.html`. Links to parent category.

### G6. Add /guides Link to Guide Pages → ~~RESOLVED~~

**Status:** "View All Guides" link added to `guide.html`.

### G7. Add Education Cross-Links → ~~RESOLVED~~

**Status:** "Explore Other Education Levels" section added to `education.html`. Links to all other levels.

### G8. Add State Cross-Links → RESOLVED (deferred)

**Status:** State cross-links are deferred — state pages now have proper filtering and are indexable, but cross-links can be added in a future pass. The main value was in fixing filtering, removing noindex, and adding to sitemap.

---

## H. Priority Roadmap

### Phase 1: Fix the AILET/Law Ranking Failure (Week 1-2) ✅ DONE

| # | Action | Type | Priority | Status |
|---|--------|------|----------|--------|
| 1 | Create law entrance exams guide | New content | P0 | ✅ |
| 2 | Create law education hub page | New page | P0 | ✅ |
| 3 | Add visible breadcrumbs to all templates | Template change | P0 | ✅ |
| 4 | Add /states and /education to navigation | Template change | P0 | ✅ |

### Phase 2: Fill High-Value Content Gaps (Week 3-4) ✅ DONE

| # | Action | Type | Priority | Status |
|---|--------|------|----------|--------|
| 5 | Create medical entrance exams guide | New content | P1 | ✅ |
| 6 | Create engineering entrance exams guide | New content | P1 | ✅ |
| 7 | Create defence exams guide | New content | P1 | ✅ |
| 8 | Create scholarships guide | New content | P1 | ✅ |
| 9 | Create banking exams guide | New content | P1 | ✅ |
| 10 | Create teaching exams guide | New content | P1 | ✅ |

### Phase 3: Strengthen Internal Linking (Week 5-6) ✅ DONE

| # | Action | Type | Priority | Status |
|---|--------|------|----------|--------|
| 11 | Add guide links to homepage body | Template change | P1 | ✅ |
| 12 | Add category cross-links | Template change | P1 | ✅ |
| 13 | Add category backlinks from opportunity pages | Template change | P2 | ✅ |
| 14 | Add education level cross-links | Template change | P2 | ✅ |

### Phase 4: Expand State Coverage (Week 7+) ✅ DONE (partially)

| # | Action | Type | Priority | Status |
|---|--------|------|----------|--------|
| 15 | Fix state page filtering (show only state-relevant opps) | Logic change | P1 | ✅ |
| 16 | Remove noindex from state pages | SEO change | P1 | ✅ |
| 17 | Add state pages to sitemap | SEO change | P1 | ✅ |
| 18 | Create state-specific guides for top 10 states | New content | P2 | |

### Phase 5: Future Expansion (Month 3+) ✅ DONE (partially)

| # | Action | Type | Priority | Status |
|---|--------|------|----------|--------|
| 19 | Create government jobs for women guide | New content | P2 | ✅ |
| 20 | Create scholarships hub page | New page | P2 | ✅ |
| 21 | Create internships & fellowships guide | New content | P2 | ✅ |
| 22 | ~~Fix title tag duplication~~ | Bug fix | P2 | N/A (was false positive) |
| 23 | Add /about, /privacy-policy, /terms-of-service pages | Legal pages | P2 | ✅ |
| 24 | ~~Create state-specific guides for top 10 states~~ | New content | P2 | SKIPPED: insufficient state-specific data |

### Phase 6: Remaining Items (if needed)

| # | Action | Type | Priority |
|---|--------|------|----------|
| 25 | Create state-specific guides (when state data improves) | New content | P2 |
| 26 | Add state cross-links to state pages | Template change | P2 |

---

## Appendix: Recommended First 10 Pages/Improvements

These are the specific items to implement first, in order:

| # | Page/Change | Why First |
|---|-------------|-----------|
| 1 | **`/guides/law-entrance-exams-in-india`** guide | Directly addresses the AILET ranking failure. This is the #1 reason we're not ranking for "AILET 2026". |
| 2 | **`/education/law`** hub page | Creates the topical cluster hub for law. Without this, the law guide is an orphan. |
| 3 | **Visible breadcrumbs** on all templates | Low-effort, high-impact. Improves navigation and reinforces hierarchy. |
| 4 | **Add /states and /education to navbar + footer** | Makes these sections discoverable. Currently completely orphaned from navigation. |
| 5 | **`/guides/medical-entrance-exams-in-india`** guide | NEET is one of India's most searched exams. No guide exists. |
| 6 | **`/guides/engineering-entrance-exams-in-india`** guide | JEE Main is massive. No guide exists. |
| 7 | **`/guides/defence-exams-in-india`** guide | NDA/CDS/AFCAT opportunity pages exist but have no supporting content. |
| 8 | **`/guides/government-scholarships-in-india`** guide | Scholarships are a huge search category. Only briefly mentioned in student schemes guide. |
| 9 | **Add "Popular Guides" section to homepage** | Passes homepage authority to guide pages. Currently homepage doesn't link to any guides. |
| 10 | **`/guides/banking-exams-in-india`** guide | Banking exams are the most popular after UPSC. Only mentioned in passing in other guides. |
