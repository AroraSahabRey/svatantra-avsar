# Opportunity Coverage Audit — स्वतंत्र AVSAR

**Date:** 2026-09-05
**Database:** 108 real opportunities (82 unique + 26 additional)
**Status:** P0 data-quality fixes completed (2026-09-05). P1 coverage expansion completed (2026-09-05): 8 new high-value opportunities added (5 exams + 3 schemes).

---

## Executive Summary

The database has **108 opportunities** across 3 categories (37 exams, 44 schemes, 27 business). Data quality is strong in core fields (100% have name, description, source, tags) but has significant gaps in completeness (0% have application_process, required_documents, application_opening_date). **27 expired exams were status=active (fixed to completed on 2026-09-05).** P1 coverage added SBI PO, SBI Clerk, RBI Grade B, SSC GD Constable, UPSC CAPF (exams), NPS, FAME India/PM E-Drive, and PLI Schemes (schemes). Remaining gaps include LIC exams, RRB ALP, teaching exams, and recent government schemes.

---

## 1. Database Overview

| Metric | Count |
|--------|-------|
| Total opportunities | 108 |
| Exams | 37 |
| Schemes | 44 |
| Business | 27 |
| National scope | 106 |
| State scope | 2 (Delhi only) |
| Active status | 73 |
| Completed | 33 (expired exams, fixed 2026-09-05) |
| Discontinued | 2 (NTSE, KVPY) |

---

## 2. Field Completeness

### 2.1 Core Fields (100% complete)

| Field | Coverage |
|-------|----------|
| name | 100% |
| category | 100% |
| type | 100% |
| scope | 100% |
| description | 100% |
| full_description | 100% |
| source_organization | 100% |
| official_website_url | 100% |
| status | 100% |
| official_sources | 100% |
| tags | 100% |

### 2.2 Partially Complete Fields

| Field | Coverage | Gap |
|-------|----------|-----|
| application_url | 71% | 29 opportunities lack application URLs |
| target_beneficiaries | 68% | 32 opportunities lack eligibility data |
| benefits | 68% | 32 opportunities lack benefit descriptions |
| application_closing_date | 30% | 70 opportunities lack deadlines |
| exam_date | 30% | 70 opportunities lack exam dates |
| education_levels | 32% | 68 opportunities (all schemes/business) lack education levels |
| min_age | 17% | 83 opportunities lack age data |
| max_age | 16% | 84 opportunities lack age data |

### 2.3 Empty Fields (0% complete)

| Field | Impact |
|-------|--------|
| application_process | **HIGH** — Users cannot know how to apply |
| required_documents | **HIGH** | Users cannot prepare applications |
| application_opening_date | MEDIUM — Users cannot plan ahead |

---

## 3. Deadline & Freshness Analysis

### 3.1 Expired Deadlines (27 exams) ✅ FIXED

All 27 exams with deadlines before 2026-09-05 have been updated to `status: "completed"` (2026-09-05):

| Exam | Closing Date | Days Expired |
|------|-------------|--------------|
| NIFT 2026 | 2026-01-31 | 227 |
| JEE Main 2026 | 2026-03-01 | 188 |
| UPSC CSE 2026 | 2026-03-15 | 174 |
| UPSC IFS 2026 | 2026-03-15 | 174 |
| NID 2026 | 2026-03-15 | 174 |
| AILET 2026 | 2026-03-15 | 174 |
| IBPS PO 2026 | 2026-03-31 | 158 |
| CLAT 2026 | 2026-03-31 | 158 |
| CUET UG 2026 | 2026-03-31 | 158 |
| UPSC ESE 2026 | 2026-04-01 | 157 |
| IBPS Clerk 2026 | 2026-04-10 | 148 |
| NDA 2026 | 2026-04-10 | 148 |
| SSC CGL 2026 | 2026-04-15 | 143 |
| CDS 2026 | 2026-04-15 | 143 |
| NEET-UG 2026 | 2026-04-15 | 143 |
| ISS 2026 | 2026-04-15 | 143 |
| Delhi Police 2026 | 2026-04-20 | 138 |
| CMS 2026 | 2026-04-20 | 138 |
| IPMAT 2026 | 2026-04-20 | 138 |
| SSC CHSL 2026 | 2026-04-25 | 133 |
| AFCAT 2026 | 2026-04-30 | 128 |
| RRB NTPC 2026 | 2026-05-01 | 127 |
| UGC NET 2026 | 2026-05-10 | 118 |
| RRB Group D 2026 | 2026-05-15 | 113 |
| CTET 2026 | 2026-05-15 | 113 |
| SSC MTS 2026 | 2026-05-20 | 108 |
| CSIR-UGC NET 2026 | 2026-05-20 | 108 |

### 3.2 Upcoming Deadlines (3 exams)

| Exam | Closing Date |
|------|-------------|
| CAT 2026 | 2026-09-15 |
| GATE 2026 | 2026-10-01 |
| CEED 2026 | 2026-10-20 |

### 3.3 No Deadline (70 opportunities)

All 41 schemes and 27 business opportunities, plus 2 discontinued exams, have no deadline. This is expected for schemes (ongoing) but some schemes have application windows that should be tracked.

### 3.4 Year-Specific Data

All 30 exam entries reference "2026" in their names. These will need 2027 versions when new notifications are released. **No entries reference 2024 or 2025** (good — no stale data).

---

## 4. Duplication Analysis

### 4.1 Slug Duplication

**No duplicate slugs found.** All 100 opportunities generate unique slugs.

### 4.2 Near-Duplicate Content

| Pair | Issue |
|------|-------|
| Pradhan Mantri Fasal Bima Yojana ↔ PMFBY - Restructured Weather Based | Same scheme, different variants. Should be merged or clearly differentiated. |

### 4.3 Potential Overlap

| Pair | Issue |
|------|-------|
| Skill India ↔ PMKVY Skill Scheme | Overlapping skill development programs. Different but related. |
| National Rural Livelihoods Mission ↔ DAY-NRLM | Same program, different naming. Potentially duplicate. |
| MSME Registration ↔ Udyam Registration | Udyam IS the MSME registration. Should clarify relationship. |

---

## 5. Category Analysis

### 5.1 Exams (32)

All 32 exams are `competitive_exam` type. No variety in exam types.

**Missing exam types:**
- Entrance exams (beyond current set)
- Certification exams
- Departmental exams
- State-level PSC exams

### 5.2 Schemes (41)

Good variety across 26 different scheme types. Strongest coverage in:
- Insurance (4): PMJJBY, PMSBY, PMFBY, Ayushman Bharat
- Scholarship (4): NSP, Post Matric, Central Sector, AICTE
- Food security (3): NFSA, PMGKAY, One Nation One Ration Card
- Skill development (2): PMKVY, PM Vishwakarma

**Missing scheme types:**
- Electric vehicle subsidies (FAME, ELI)
- Semiconductor/PLI schemes
- Urban development (AMRUT, Smart Cities)
- Pension schemes (NPS, Shram Yogi Maandhan)
- Digital governance schemes

### 5.3 Business (27)

Good coverage of MSME support. Strongest in:
- Registration (3): MSME, GST, FSSAI
- Subsidy (4): PMFME, EPCG, ZED, RAMP
- Business support (8): Various

**Missing business support:**
- IEC (Import Export Code)
- Trademark/Patent/Copyright registration
- ISO certification
- BEE rating
- BIS hallmarking

---

## 6. Education Level Coverage

| Level | Opportunities | Gap |
|-------|--------------|-----|
| graduate | 20 | Adequate |
| postgraduate | 19 | Adequate |
| 12th | 14 | Adequate |
| doctorate | 4 | Low |
| 10th | 3 | Low |
| diploma | 0 | **MISSING** |
| law | 0 | **MISSING** |
| medical | 0 | **MISSING** |
| engineering | 0 | **MISSING** |

**68 opportunities (68%) have no education_levels data.** All schemes and business opportunities lack this field. This severely limits the matching engine's ability to recommend schemes to users.

---

## 7. State Coverage

| Metric | Value |
|--------|-------|
| States with coverage | 1/33 (Delhi only) |
| National scope | 98 |
| State scope | 2 |

**Only Delhi has state-specific data** (Delhi Police Constable, AILET). No other state has any state-specific opportunities tagged. This means:
- State pages will show mostly empty results
- Location-based matching is impossible
- State-specific queries cannot be served

---

## 8. Eligibility Data Quality

### 8.1 Age Data

| Metric | Exams (32) | Schemes (41) | Business (27) |
|--------|-----------|-------------|--------------|
| Has min_age | 17 (53%) | 0 | 0 |
| Has max_age | 16 (50%) | 0 | 0 |

**15 exams lack age data entirely:** UGC NET, NTSE, KVPY, CTET, GATE, CAT, CLAT, NID, JEE Main, CSIR-UGC NET, IPMAT, NIFT, AILET, CUET, CEED.

### 8.2 Target Beneficiaries

| Category | Has data | Missing |
|----------|----------|---------|
| Exams | 32 (100%) | 0 |
| Schemes | 28 (68%) | 13 |
| Business | 8 (30%) | 19 |

### 8.3 Benefits

| Category | Has data | Missing |
|----------|----------|---------|
| Exams | 0 (0%) | 32 |
| Schemes | 36 (88%) | 5 |
| Business | 32 (100%) | 0 |

---

## 9. Missing Major Opportunity Areas

### 9.1 Missing Exams (Highest Priority)

| Exam | Category | Why Missing Matters |
|------|----------|-------------------|
| **SBI PO** | Banking | India's largest bank, most sought-after banking exam |
| **SBI Clerk** | Banking | Massive recruitment, entry-level banking |
| **RBI Grade B** | Banking | Premier banking regulatory exam |
| **RBI Assistant** | Banking | Entry-level RBI position |
| **SSC GD Constable** | Defence/Police | Largest police recruitment (lakhs of posts) |
| **UPSC CAPF** | Defence/Police | Central Armed Police Forces recruitment |
| **RRB ALP** | Railway | Assistant Loco Pilot, large recruitment |
| **LIC AAO** | Insurance | Insurance sector recruitment |
| **LIC ADO** | Insurance | Insurance development officer |
| **KVS Teaching** | Teaching | Kendriya Vidyalaya teaching jobs |
| **DSSSB Teaching** | Teaching | Delhi teaching recruitment |
| **NTA CUET PG** | Entrance | Postgraduate university entrance |
| **FCI Recruitment** | Government | Food Corporation of India |
| **IOCL/BPCL/HPCL** | PSU | Oil sector PSU recruitment |
| **ONGC Recruitment** | PSU | Energy sector PSU recruitment |
| **ISRO Recruitment** | PSU | Space research recruitment |
| **DRDO Recruitment** | PSU | Defence research recruitment |
| **NCC Special Entry** | Defence | Officer recruitment through NCC |
| **JAG Entry** | Defence | Judge Advocate General (law graduates) |
| **Indian Coast Guard** | Defence | Coast guard recruitment |
| **BSF/CISF/ITBP/SSB** | Police | Paramilitary forces recruitment |

### 9.2 Missing Schemes (High Priority)

| Scheme | Category | Why Missing Matters |
|--------|----------|-------------------|
| **National Pension System (NPS)** | Pension | Universal pension scheme |
| **PM Kisan Maandhan** | Pension | Pension for small farmers |
| **PM Shram Yogi Maandhan** | Pension | Pension for unorganized workers |
| **FAME India** | Electric Vehicle | EV adoption subsidies |
| **PLI Schemes** | Manufacturing | Production-linked incentives (multiple sectors) |
| **Semiconductor Mission** | Technology | India's chip manufacturing push |
| **AMRUT 2.0** | Urban | Urban water/sewage infrastructure |
| **Smart Cities Mission** | Urban | Urban development |
| **PM eBus Sewa** | Transport | Electric bus deployment |
| **Atal Tinkering Labs** | Education | Innovation labs in schools |
| **PM PRANAM** | Agriculture | Alternative fertilizer promotion |
| **GOBARdhan** | Environment | Waste-to-energy |
| **PM PVTG** | Welfare | Particularly vulnerable tribal groups |
| **Digital India RISC-V** | Technology | Open-source chip development |

### 9.3 Missing Business Support (Medium Priority)

| Support Type | Why Missing Matters |
|-------------|-------------------|
| **IEC Code** | Import/export registration |
| **Trademark Registration** | IP protection for businesses |
| **Patent Filing** | Innovation protection |
| **Copyright Registration** | Creative work protection |
| **ISO Certification** | Quality management certification |
| **BEE Rating** | Energy efficiency certification |
| **BIS Hallmarking** | Product quality certification |

---

## 10. Prioritized Recommendations

### P0 — Critical (Data Integrity) ✅ COMPLETED

| # | Action | Impact | Status |
|---|--------|--------|--------|
| 1 | **Mark 27 expired exams as `completed`** | Prevents showing stale deadlines to users | ✅ Done |
| 2 | **Add `education_levels` to scheme/business opps** | Enables education-based matching | ✅ Done (8 added; 60 remain for P1 data enrichment) |
| 3 | **Merge/clarify PMFBY duplicate entries** | Reduces confusion | Deferred |
| 4 | **Add `application_process` to at least exam opportunities** | Users cannot apply without knowing how | Deferred |

**P0 Data Integrity Tests Added:** 9 tests in `TestExpiredStatusIntegrity` and `TestEducationLevelsIntegrity` classes in `tests/unit/test_production_readiness.py`.

### P1 — High Value (Missing Content) ✅ COMPLETED

| # | Action | Impact | Status |
|---|--------|--------|--------|
| 5 | **Add SBI PO and SBI Clerk** | Most-searched banking exams | ✅ Done |
| 6 | **Add RBI Grade B** | Premier banking exam | ✅ Done |
| 7 | **Add SSC GD Constable** | Largest police recruitment | ✅ Done |
| 8 | **Add UPSC CAPF** | Major defence exam | ✅ Done |
| 9 | **Add National Pension System (NPS)** | Universal pension scheme | ✅ Done |
| 10 | **Add FAME India / EV subsidies** | High-growth sector | ✅ Done (as PM E-Drive) |
| 11 | **Add PLI Schemes** | Major manufacturing initiative | ✅ Done |
| 12 | **Add age data to 15 exams missing it** | Enables age-based matching | Deferred |
| 13 | **Add `target_beneficiaries` to schemes missing it** | Improves eligibility matching | Deferred |

### P2 — Medium Value (Completeness)

| # | Action | Impact |
|---|--------|--------|
| 14 | **Add RRB ALP** | Large railway recruitment |
| 15 | **Add LIC AAO and LIC ADO** | Insurance sector coverage |
| 16 | **Add KVS/DSSSB Teaching** | Teaching exam coverage |
| 17 | **Add IEC Code, Trademark, Patent** | Business registration coverage |
| 18 | **Add RBI Assistant** | Premier banking clerk exam |
| 19 | **Add `required_documents` to exam opportunities** | Application preparation |
| 20 | **Add `application_opening_date` to exams** | Planning ahead |

### P3 — Low Value (Nice to Have)

| # | Action | Impact |
|---|--------|--------|
| 21 | **Add PSU recruitment (IOCL, ONGC, ISRO, DRDO)** | Government job coverage |
| 22 | **Add AMRUT, Smart Cities** | Urban development coverage |
| 23 | **Add ISO, BEE, BIS certifications** | Business quality coverage |
| 24 | **Add state-specific data for top 10 states** | Location-based matching |
| 25 | **Add 2027 versions of exams when notified** | Freshness maintenance |

---

## 11. Data Quality Issues Summary

| Issue | Count | Severity |
|-------|-------|----------|
| Expired deadlines with `active` status | 27 | **HIGH** |
| Missing `education_levels` | 68 | **HIGH** |
| Missing `application_process` | 100 | **HIGH** |
| Missing `required_documents` | 100 | **MEDIUM** |
| Missing `application_opening_date` | 100 | **MEDIUM** |
| Missing age data (exams) | 15 | **MEDIUM** |
| Short descriptions (<50 chars) | 13 | **LOW** |
| Missing `target_beneficiaries` | 32 | **MEDIUM** |
| Near-duplicate schemes | 2 pairs | **LOW** |
| State coverage gap | 32 states | **MEDIUM** |

---

## 12. Recommended Immediate Actions

1. **Batch update:** Mark 27 expired exams as `status: "completed"` or add a new `expired` status
2. **Batch update:** Add `education_levels: ["all"]` or relevant levels to 68 scheme/business entries
3. **Content addition:** Add 5 highest-missing exams (SBI PO, SBI Clerk, RBI Grade B, SSC GD, CAPF)
4. **Content addition:** Add 3 highest-missing schemes (NPS, FAME, PLI)
5. **Field enrichment:** Add `application_process` text to top 20 most-viewed opportunities
6. **Field enrichment:** Add `min_age`/`max_age` to 15 exams missing age data

---

*Audit performed by read-only analysis of `REAL_OPPORTUNITIES` in `backend/app/utils/real_data.py`. No code changes were made. All 513 tests remain passing.*
