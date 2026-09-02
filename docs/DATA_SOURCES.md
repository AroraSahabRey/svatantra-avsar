# Data Sources Specification

## Overview

The platform's value depends on accurate, verified data. This document outlines how data is sourced, stored, and maintained.

## Data Philosophy

1. **Never fabricate government information**
2. **Always cite official sources**
3. **Track verification dates**
4. **Mark demo data clearly**
5. **Enable easy updates when information changes**

## Data Categories

### 1. Competitive Exams

**Source Types:**
- Official examination authority websites
- Official notifications (PDFs)
- Government gazette notifications

**Examples of Official Sources:**
- UPSC: https://upsc.gov.in
- SSC: https://ssc.nic.in
- IBPS: https://ibps.in
- RBI: https://rbi.org.in
- State PSCs: Individual state websites
- Railway Recruitment Boards: https://rrbapply.gov.in

**Data Points to Capture:**
- Exam name (exact from notification)
- Conducting organization (official name)
- Eligibility criteria (verbatim from notification)
- Important dates (from official notification)
- Application URL (official portal)
- Fee structure (if applicable)
- Exam pattern (from official notification)

### 2. Government Schemes

**Source Types:**
- Ministry/Department websites
- Official scheme portals
- Government press releases
- Lok Sabha/Rajya Sabha questions
- Gazette notifications

**Examples of Official Sources:**
- PM-KISAN: https://pmkisan.gov.in
- MGNREGA: https://nrega.nic.in
- Ujjwala: https://www.pmuy.gov.in
- Mudra Loan: https://www.mudra.org.in
- State-specific scheme portals

**Data Points to Capture:**
- Scheme name (official)
- Administering ministry/department
- Purpose and objectives
- Eligibility criteria (official)
- Benefits (official amounts/terms)
- Application process
- Required documents
- Official website
- Official application portal
- State availability

### 3. Business Opportunities

**Source Types:**
- MSME ministry resources
- Industry-specific government programs
- State industrial development corporations
- Banking sector programs (Mudra, Stand-Up India)

**Data Points to Capture:**
- Business type/industry
- Relevant government schemes
- Financing options
- Training requirements
- Regulatory requirements
- Market considerations

## Verification Process

### When Adding Data

1. Find the primary official source
2. Record the URL
3. Capture the information
4. Note the date of access
5. Set verification_status to "verified"
6. Record last_verified_date

### When Updating Data

1. Check official sources for changes
2. Update information if changed
3. Record the update date
4. Update last_verified_date
5. Log the change in audit_logs

### Periodic Verification

- Monthly: Check high-priority opportunities for updates
- Quarterly: Review all active opportunities
- Annually: Full data audit

## Demo Data

### Requirements

All demo data must be clearly marked:

```json
{
  "is_demo": true,
  "demo_notice": "This is demonstration data for development purposes. Do not use for real eligibility decisions."
}
```

### Demo Data Examples

For development and testing, create realistic but clearly fake opportunities:

```
"DEMO: Sample State Government Scholarship"
"DEMO: Example National Exam 2026"
"DEMO: Fictional Business Support Scheme"
```

### What Demo Data Should Demonstrate

- Different eligibility rule structures
- Various opportunity statuses
- Different categories
- Multiple states
- Edge cases (expired, upcoming, etc.)

## Data Ingestion

### Admin Panel (Primary)

Admins add data through the admin interface:
1. Enter opportunity details
2. Add eligibility rules
3. Add official sources
4. Add important dates
5. Verify and publish

### Bulk Import (Future)

CSV/JSON import for initial data population:
```csv
name,category,state,education_min,education_max,age_min,age_max,source_url
UPSC CSE,exams,National,graduate,,21,32,https://upsc.gov.in
```

### API Integration (Future)

- Scrape official portals (with permission)
- Government open data APIs
- Manual verification required for all auto-imported data

## Data Quality Rules

### Official URLs
- Must be valid HTTP/HTTPS URLs
- Must point to government domains (.gov.in, .nic.in, etc.)
- Must not be third-party coaching sites

### Dates
- Must be valid dates
- Application closing date must be after opening date
- Exam date should be after application closing date

### Descriptions
- Minimum 50 characters
- Must be factual, not promotional
- Must not contain guarantees of benefits

## State List

India's states and union territories for data entry:

### States (28)
Andhra Pradesh, Arunachal Pradesh, Assam, Bihar, Chhattisgarh, Goa, Gujarat, Haryana, Himachal Pradesh, Jharkhand, Karnataka, Kerala, Madhya Pradesh, Maharashtra, Manipur, Meghalaya, Mizoram, Nagaland, Odisha, Punjab, Rajasthan, Sikkim, Tamil Nadu, Telangana, Tripura, Uttar Pradesh, Uttarakhand, West Bengal

### Union Territories (8)
Andaman and Nicobar Islands, Chandigarh, Dadra and Nagar Haveli and Daman and Diu, Delhi, Jammu and Kashmir, Ladakh, Lakshadweep, Puducherry

## Education Levels (Standardized)

```
below_10th
10th
12th
diploma
undergraduate
graduate
postgraduate
doctorate
```

## Category List (Reservation Categories)

```
general
sc          # Scheduled Caste
st          # Scheduled Tribe
obc         # Other Backward Classes
ews         # Economically Weaker Section
ph          # Persons with Disabilities
ex_servicemen
```
