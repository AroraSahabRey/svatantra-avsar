# Product Specification

## Overview

**स्वतंत्र AVSAR** is an independent platform that helps people in India discover opportunities tailored to their profile. Users enter personal, educational, geographic, financial, and professional information, and the platform surfaces relevant opportunities with clear explanations of eligibility.

## Core Value Proposition

Answer: **"What opportunities are available to me?"**

Not a generic directory. A personalized discovery engine that connects users to:

- Competitive examinations
- Government schemes
- Business opportunities linked to government schemes

## User Flow

```
Person → Profile → Eligibility Check → Matched Opportunities → Explanations → Action → Official Source
```

## MVP Categories

### 1. Competitive Exams (Exams)
Government and public-sector examinations (SSC, UPSC, Banking, Railways, State PSC, etc.)

### 2. Government Schemes (Schemes)
Central and state government welfare, subsidy, and support programs.

### 3. Business Opportunities (Business)
Business types that may connect to government financing, schemes, or support programs.

## Trust Principle

This is an **information and discovery platform**. It is NOT an official government website.

### Required Language
- "Potentially eligible"
- "Based on the information you provided"
- "Subject to official verification"
- "Check the latest official notification"

### Prohibited Language
- "You will receive this subsidy"
- "You are guaranteed to qualify"
- "The government will approve your application"
- "96% eligible" (no fake precision)

### Every stored opportunity must have:
- Source organization
- Official source URL(s)
- Application URL (where available)
- Notification URL (where available)
- Last verified date
- Verification status

## MVP User Stories

### Onboarding (Phase 3 — Implemented)
1. User selects categories of interest (exams, schemes, business)
2. User answers progressive profile questions relevant to selected categories:
   - Date of birth (for age-based eligibility)
   - State (for location-based opportunities)
   - Education level (for qualification matching)
   - Category (optional, for reservation-based schemes)
   - Employment status
   - Business profile (conditional — only if business interest selected)
     - Business stage
     - Industry interests
     - Investment range
3. User reviews profile before submission
4. Platform generates personalized opportunity matches

### Discovery (Phase 3 — Implemented)
5. User sees matched opportunities grouped by category
6. Each opportunity shows eligibility status (likely eligible, verification needed, may become eligible)
7. User can filter by category using tabs
8. Stats bar shows count of matches per category

### Detail (Phase 4+)
9. User views full opportunity detail with eligibility explanation
10. User sees official sources and links
11. User understands next steps

### Account (Phase 8+)
12. User can create account to save profile and opportunities
13. User can update profile and re-check eligibility
14. User sees upcoming deadlines

### Admin (Phase 10+)
15. Admin can add/edit/delete opportunities
16. Admin can manage eligibility rules
17. Admin can manage official sources
18. Admin can track verification dates

## Non-Goals (MVP)
- AI-powered recommendations
- Real-time notifications
- Payment processing
- Affiliate partnerships
- Mobile apps
- Multi-language support (English only for MVP)
