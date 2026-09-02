# Roadmap

## Development Phases

### Phase 0: Planning & Documentation ✅
- [x] Project structure
- [x] Product specification
- [x] Architecture specification
- [x] Design specification
- [x] Database specification
- [x] Eligibility engine specification
- [x] API specification
- [x] Security specification
- [x] SEO specification
- [x] Deployment specification
- [x] Development guide
- [x] Data sources specification
- [x] Roadmap

### Phase 1: Frontend Design System
**Goal:** Establish the visual foundation.

- [ ] CSS design tokens (colors, typography, spacing)
- [ ] Base/reset CSS
- [ ] Layout system (grid, containers)
- [ ] Typography system
- [ ] Button components
- [ ] Card components
- [ ] Form elements
- [ ] Badge/status components
- [ ] Navigation (desktop + mobile)
- [ ] Footer
- [ ] Animation/transition system
- [ ] Responsive breakpoint system
- [ ] Accessibility helpers

### Phase 2: Homepage
**Goal:** Editorial homepage inspired by Newsio reference.

- [ ] Hero section
- [ ] Category cards section
- [ ] Featured opportunities section
- [ ] How it works section
- [ ] Personalized matching preview
- [ ] Government opportunity section
- [ ] Business opportunity section
- [ ] Trust/source explanation section
- [ ] FAQ section
- [ ] CTA section
- [ ] Footer

### Phase 3: Profile Onboarding
**Goal:** Beautiful multi-step questionnaire.

- [ ] Step indicator/progress bar
- [ ] Step 1: Category selection
- [ ] Step 2: Date of birth
- [ ] Step 3: State selection
- [ ] Step 4: District (conditional)
- [ ] Step 5: Education level
- [ ] Step 6: Education stream
- [ ] Step 7: Category (reservation)
- [ ] Step 8: Employment status
- [ ] Step 9: Business status (conditional)
- [ ] Step 10: Capital range (conditional)
- [ ] Step 11: Business interests (conditional)
- [ ] Summary/review step
- [ ] Smooth step transitions
- [ ] Mobile-optimized inputs

### Phase 4: Mock Opportunity Results
**Goal:** Complete user flow with demo data.

- [ ] Results page layout
- [ ] Category tabs with counts
- [ ] Opportunity cards with eligibility badges
- [ ] Filter sidebar/drawer
- [ ] Sort functionality
- [ ] Search bar
- [ ] Pagination
- [ ] Opportunity detail page (mock data)
- [ ] Eligibility explanation display
- [ ] Official sources section
- [ ] Related opportunities

### Phase 5: Backend Foundation
**Goal:** Working FastAPI application.

- [ ] FastAPI project setup
- [ ] Configuration management (pydantic-settings)
- [ ] Database connection (SQLAlchemy)
- [ ] CORS setup
- [ ] Error handling middleware
- [ ] Health check endpoint
- [ ] Alembic migration setup
- [ ] Base model classes (timestamps, UUIDs)

### Phase 6: Database Implementation
**Goal:** Complete normalized schema.

- [ ] Users table
- [ ] Profiles table
- [ ] Opportunity categories table
- [ ] Opportunities table
- [ ] Eligibility rules table
- [ ] Eligibility conditions table
- [ ] Benefits table
- [ ] Important dates table
- [ ] Official sources table
- [ ] Documents table
- [ ] Business opportunities table
- [ ] Business scheme links table
- [ ] Saved opportunities table
- [ ] User activity table
- [ ] Audit logs table
- [ ] All indexes
- [ ] Seed demo data

### Phase 7: Eligibility Engine
**Goal:** Deterministic rule evaluation.

- [ ] Rule parser
- [ ] Condition evaluator
- [ ] Operator implementations (eq, neq, gt, gte, lt, lte, in, nin, contains, before, after, between)
- [ ] AND/OR logic
- [ ] Age calculation from DOB
- [ ] State matching
- [ ] Education matching
- [ ] Category matching
- [ ] Explanation generator
- [ ] Edge case handling
- [ ] Unit tests

### Phase 8: API Implementation
**Goal:** Complete REST API.

- [ ] Auth endpoints (register, login, me, refresh)
- [ ] Profile endpoints (get, create, update, delete)
- [ ] Opportunity endpoints (list, detail)
- [ ] Category-filtered endpoints (exams, schemes, businesses)
- [ ] Eligibility check endpoint
- [ ] Recommendations endpoint
- [ ] Saved opportunities endpoints
- [ ] Search endpoint
- [ ] Admin CRUD endpoints
- [ ] Pagination
- [ ] Filtering
- [ ] Sorting
- [ ] Full-text search

### Phase 9: Frontend-Backend Integration
**Goal:** Replace mock data with real API data.

- [ ] API client module
- [ ] Authentication flow
- [ ] Profile creation via API
- [ ] Opportunity listing from API
- [ ] Eligibility check from API
- [ ] Search from API
- [ ] Save/unsave from API
- [ ] Loading states
- [ ] Error states
- [ ] Empty states

### Phase 10: Admin Panel
**Goal:** Content management interface.

- [ ] Admin authentication
- [ ] Dashboard with stats
- [ ] Opportunity list with search/filter
- [ ] Opportunity create/edit form
- [ ] Eligibility rules editor
- [ ] Official sources management
- [ ] Important dates management
- [ ] Benefits management
- [ ] Documents management
- [ ] Verification tracking
- [ ] Audit log viewer
- [ ] Category management

### Phase 11: SEO Implementation
**Goal:** Fully indexable pages.

- [ ] Dynamic meta tags per page
- [ ] Open Graph tags
- [ ] JSON-LD structured data
- [ ] XML sitemap generation
- [ ] Canonical URLs
- [ ] Clean URL slugs
- [ ] Semantic HTML audit
- [ ] robots.txt

### Phase 12: Testing & Security Hardening
**Goal:** Production-ready quality.

- [ ] Unit tests for eligibility engine
- [ ] Unit tests for services
- [ ] Integration tests for API endpoints
- [ ] Authentication tests
- [ ] Input validation tests
- [ ] Frontend responsive testing
- [ ] Accessibility audit
- [ ] Security audit
- [ ] Performance optimization
- [ ] Load testing (basic)

### Phase 13: Deployment
**Goal:** Live production deployment.

- [ ] Deployment documentation
- [ ] Nginx configuration
- [ ] SSL/TLS setup
- [ ] Database backup strategy
- [ ] Monitoring setup
- [ ] Error tracking
- [ ] Performance monitoring
- [ ] Go-live checklist

## Actual Implementation Phases

The actual implementation follows a different phase numbering than the original plan above.

### Phase 0: Planning & Documentation ✅
### Phase 1: Frontend Design System ✅
### Phase 2: Homepage ✅
### Phase 3: Onboarding + Demo Results ✅
### Phase 4: Backend Foundation ✅
### Phase 5: End-to-End Integration ✅
### Phase 6: Real Opportunity Data Pipeline ✅
- 40 real opportunities (exams, schemes, business)
- Alembic migrations (001, 002)
- Import service with validation/dedup/logging
- Search API endpoint
- Data quality service

### Phase 7: Personalized Matching Engine ✅
- RelevanceService (9 weighted signals)
- DeadlineService (IST-aware)
- ProfileCompletenessService (interest-based)
- SmartFollowUpService (impact-based)
- Enhanced MatchingService (full pipeline)
- Enhanced EligibilityEngine (improved explanations)
- POST /api/v1/matches (full response)
- Improved opportunity detail page
- "Why This Matches" UI component

### Phase 7.5: Product QA ✅
- QA Profile Suite (10 realistic Indian profiles)
- 82 QA tests (all passing)
- Data quality report (100/100 score)
- Edge case testing (age boundaries, missing fields, category/boolean/education rules)
- Human-sense validation
- docs/QA.md

### Phase 8: SEO + Organic Traffic Architecture ✅
- Jinja2 template-based server-side rendering
- SEO utilities (meta tags, structured data, breadcrumbs, slugs)
- Opportunity detail SEO pages
- Category landing pages (/exams, /schemes, /business)
- State landing pages (/states/<state>)
- Education landing pages (/education/<level>)
- Guide pages (/guides/<slug>)
- Dynamic sitemap.xml
- robots.txt
- Canonical URLs
- Open Graph / Twitter card metadata
- JSON-LD structured data (WebSite, BreadcrumbList, Article, FAQPage, CollectionPage)
- Internal linking architecture
- Related opportunities logic
- Indexation control (noindex for search, drafts, demos)
- Analytics hooks (8 events)
- Ad slot preparation (inactive)
- SEO audit tool (python -m app.utils.seo_audit)
- 5 initial informational guides
- 48 SEO tests (all passing)
- docs/SEO.md

### Phase 8.5: Content + Data Production Readiness ✅
- Content audit command (python -m app.utils.content_audit)
- Fixed MSME benefits encoding (Chinese character "迟延" → "delayed")
- Fixed Atal Pension Yojana URL (space removed)
- Fixed generate_slash handling (/ → -)
- Guide content rewrite (internal links, disclaimers, matching tool links)
- Internal linking audit (0 broken links, 17/34 opportunities linked from guides)
- SEO audit: 90/100 (0 critical, 0 warnings)
- Content audit: 70/100 (0 critical, 30 warnings — all expected missing application_url)
- Data quality: 100/100
- 42 production readiness tests (all passing)
- docs/CONTENT_QUALITY.md

### Phase 9A: Admin Dashboard + Opportunity Management ✅
- AdminUser model with roles (ADMIN, EDITOR, REVIEWER)
- AuditLog model for action tracking
- JWT authentication with bcrypt password hashing
- RBAC with granular permissions
- Admin login page (/admin/login)
- Admin dashboard (/admin) with stats
- Opportunity list with search, filter, sort, pagination
- Opportunity create/edit form
- Opportunity publish/unpublish/archive workflow
- Eligibility rule editor with validation
- Rule human-readable preview
- Review workflow (approve/reject/needs_changes)
- Version history tracking
- Guide management (create, edit, publish/unpublish)
- Dashboard statistics (status counts, verification counts, closing soon, expired)
- Audit logging for all admin actions
- Admin seed script (python -m app.utils.seed_admin)
- Server-rendered admin pages (Jinja2)
- Admin CSS and JS
- 57 admin tests (all passing)
- docs/ADMIN.md

### Phase 9A.5: Full Regression Cleanup ✅
- Identified and fixed all test failures systematically
- Fixed: `conftest.py` deprecated event_loop, async fixture decorators
- Fixed: `normalize_slug` underscore-to-hyphen conversion
- Fixed: `test_eligibility.py` age field (age→date_of_birth)
- Fixed: SQLite JSONB→JSON compile override
- Fixed: `eligibility_engine.py` ValueError handling for invalid dates
- Fixed: `eligibility_engine.py` potential_match logic with `any_rule_has_passed_conditions`
- Fixed: `conftest.py` removed invalid `education_levels` kwarg from Opportunity constructor
- Fixed: `relevance_service.py` rank_results Pydantic model attribute access
- Fixed: `matching_service.py` broken selectinload chain
- Fixed: `schemas/__init__.py` ProfileRequest inheriting ProfileBase validators
- Fixed: `main.py` format string `.4s`→`.4f`
- Fixed: Removed not_matched filter in matching service for transparency
- Fixed: Added `total` and `matched` to MatchResponse meta dict
- Fixed: API route separation (categories_router vs opportunities_router)
- Fixed: `business_stage` and `business_capital` validators to match contract
- Fixed: `business_industries` field accepts None
- Fixed: Made `interests` field required in ProfileRequest
- Added eligibility rules (age, education) to test conftest seed data
- Added selectinload for important_dates, benefits_list, documents in opportunity queries
- All 429 tests passing, confirmed on 2 consecutive runs

### Phase 9B.1: Public User Accounts + Persistent Profiles ✅
- User + UserProfile models (1:1 relationship, JSONB columns)
- Alembic migration 004 (users + user_profiles tables)
- Separate auth module (core/user_auth.py) — independent from admin auth
- JWT with `user:` prefix, 7-day expiry, HTTP-only session cookie
- Registration endpoint (email validation, password strength, duplicate check)
- Login/logout endpoints
- Profile CRUD endpoints (get, update, partial update, completeness)
- Password change endpoint
- Account deletion with cascade
- Match-with-profile endpoint (reuses existing matching engine)
- SSR pages: register, login, dashboard, profile edit (all noindex)
- Frontend: CSS + JS for all user pages
- Static file serving (/static mount for user.css/js)
- Page routes registered at root level (not under /api prefix)
- 32 user accounts tests (all passing)
- 461 total tests passing (429 original + 32 new)
- docs/USER_ACCOUNTS.md

### Phase 9B.2: Saved Opportunities + Personal Opportunity Dashboard ✅
- SavedOpportunity model (user_id + opportunity_id, unique constraint, cascade)
- Alembic migration 005 (saved_opportunities table)
- API: POST/DELETE /api/saved/{id}, GET /api/saved (list), GET /api/saved/check/{id}, GET /api/saved/count
- Idempotent save (200 on duplicate) and unsave (200 on non-saved)
- Pagination (limit/offset), category filtering, sorting (saved, deadline, updated)
- Deadline state enrichment using existing deadline_service
- Stale data detection ("Updated" badge when opportunity changed after save)
- Dedicated /saved page with filter tabs, sort select, pagination, empty states
- Dashboard: quick actions bar, saved section with top 5, "View all" link
- Opportunity detail page: Save/Saved button with auth awareness
- Results page: Save buttons on result cards
- Accessibility: aria-labels, keyboard support, focus-visible, 44px touch targets
- 25 saved opportunities tests (all passing)
- 486 total tests passing
- docs/SAVED_OPPORTUNITIES.md

### Phase 9B.2.5/9B.2.6: UX Audit + Critical Bug Fixes ✅
- Comprehensive UX audit (486 tests baseline)
- Fixed C1: Added `/find-opportunities` route in main.py
- Fixed C3: Updated CSS paths in all 5 user account templates (/static/css/ → /frontend/css/)
- Fixed C4: Changed saved opportunity links from /opportunity.html?id= to /opportunities/{slug}
- Fixed C5: Fixed all /find-opportunities.html broken links (14+ occurrences)
- Fixed H1: Added error state + retry to dashboard saved section
- Fixed H4: Added escapeHtml() XSS utility; applied to all user-controlled innerHTML
- Fixed M1: Added client-side registration password validation

### Phase 9B.2.7: Final Pre-Redesign Cleanup ✅
- H2: Replaced dead href="#" links on homepage featured cards → /find-opportunities
- H5: Removed invalid href attributes from div.source-card elements
- M2: Added client-side password change validation (length, uppercase, digit, match)
- M3: Added "Back to Home" logo link to /login and /register pages
- M4: Implemented save intent preservation (sessionStorage) for anonymous users — redirects to intended opportunity after auth
- M5: Added min-height: 44px to .btn-sm and .filter-btn for touch targets
- M6: Created canonical INDIAN_STATES list in config.js; imported in onboarding.js; updated profile_edit.html to use full 36-entry list (was 14)
- M7: Added missing #results-completeness and #results-follow-ups containers to find-opportunities.html
- M8: Added CSS utility classes (.u-mt-md, .u-flex-between, etc.); replaced inline styles in dashboard.html and profile_edit.html
- M9: Removed 5 duplicate CSS selectors in user.css (.dashboard-page, .dashboard-grid, @media, .dash-card, .dash-card h2)
- M10: Confirmed no remaining /static/css/components.css references (already clean)
- L4: Added rel="noopener noreferrer" to 2 external target="_blank" links in opportunity.html
- 486 tests passing, 0 failed
- JS syntax validation passed (node -c)
- docs/UX_AUDIT_9B2_7.md

## Future Phases (Post-MVP)

### Phase 14: Enhanced Features
- Government jobs category
- Scholarships category
- Loans/finance category
- Skill development programs
- Fellowships
- Grants

### Phase 15: AI Integration
- AI-assisted eligibility explanation
- Natural language search
- Opportunity comparison
- Chatbot assistant
- (Always backed by verified structured data)

### Phase 16: Notifications
- Deadline reminders
- New opportunity alerts
- Profile update suggestions
- Email notifications
- Browser notifications

### Phase 17: Monetization
- Google AdSense integration
- Affiliate partnerships
- Premium reports
- Business lead generation
- Educational partnerships

### Phase 18: Advanced Features
- Multi-language support (Hindi, regional languages)
- Mobile app (React Native / Flutter)
- User reviews/ratings
- Community features
- Government API integrations
