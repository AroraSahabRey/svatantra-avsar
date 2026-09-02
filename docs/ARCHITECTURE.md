# Architecture Specification

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT (Browser)                     │
│                                                         │
│  HTML5 + CSS3 + Vanilla JavaScript (ES6+)               │
│  ┌─────────┐ ┌──────────┐ ┌────────────┐               │
│  │ Pages   │ │Components│ │ JS Modules │               │
│  └────┬────┘ └────┬─────┘ └─────┬──────┘               │
│       └───────────┴─────────────┘                       │
│                    │ REST API calls                      │
└────────────────────┼────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  API GATEWAY (Reverse Proxy)            │
│                  Nginx / Caddy                          │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                BACKEND (FastAPI)                        │
│                                                         │
│  ┌──────────┐ ┌───────────┐ ┌──────────────────┐       │
│  │ API Layer│ │ Services  │ │ Eligibility Eng. │       │
│  │ (Routes) │ │ (Logic)   │ │ (Rules Engine)   │       │
│  └────┬─────┘ └─────┬─────┘ └────────┬─────────┘       │
│       │              │                │                  │
│  ┌────▼──────────────▼────────────────▼─────────┐       │
│  │              SQLAlchemy ORM                   │       │
│  └──────────────────┬───────────────────────────┘       │
└─────────────────────┼───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                PostgreSQL Database                      │
│                                                         │
│  users | profiles | opportunities | rules | sources     │
└─────────────────────────────────────────────────────────┘
```

## Frontend Architecture

### Module System
ES6 modules loaded via `<script type="module">`. No bundler for MVP.

```
frontend/
├── pages/
│   ├── index.html              # Homepage
│   ├── find-opportunities.html # Onboarding + results
│   ├── opportunity.html        # Opportunity detail page
│   └── design-system.html      # Phase 1 visual QA
├── css/
│   ├── tokens.css              # Design tokens (variables)
│   ├── base.css                # Reset, box-sizing, focus states
│   ├── typography.css          # 10-level type hierarchy
│   ├── layout.css              # Container, section, grid, flex
│   ├── animations.css          # Scroll reveals, stagger
│   ├── responsive.css          # Breakpoint overrides
│   ├── utilities.css           # Text, display, margin, padding
│   ├── components/
│   │   ├── buttons.css         # 6 variants × 4 sizes × 5 states
│   │   ├── cards.css           # Opportunity, category, date, stat cards
│   │   ├── badges.css          # Category, status, eligibility, tags
│   │   ├── forms.css           # Input, select, radio, checkbox, search
│   │   ├── navigation.css      # Navbar, mobile menu, bottom nav
│   │   ├── footer.css          # 4-column footer with disclaimer
│   │   └── misc.css            # Source card, toast, modal, skeleton, tabs
│   └── pages/
│       ├── homepage.css        # Homepage-specific styles
│       ├── onboarding.css      # Onboarding step/question styles
│       └── results.css         # Results page styles
├── js/
│   ├── core/
│   │   ├── config.js           # Centralized configuration (mode, API URL)
│   │   ├── api.js              # API client (demo + API mode)
│   │   ├── scroll-reveal.js    # IntersectionObserver animations
│   │   ├── navbar.js           # Sticky nav, mobile menu
│   │   └── toast.js            # Toast notification system
│   └── pages/
│       ├── hero.js             # Hero entrance + parallax
│       ├── faq.js              # FAQ accordion height transitions
│       ├── onboarding.js       # OnboardingEngine class
│       └── results.js          # Results rendering (demo + API mode)
└── assets/
    └── (empty for now)
```

### API Mode Configuration

The frontend supports two modes:
- **DEMO MODE** (default): Uses hardcoded demo data, no backend required
- **API MODE**: Communicates with the real FastAPI backend

Configuration options:
1. URL parameter: `?mode=api`
2. localStorage: `ioe_mode = 'api'`
3. Programmatic: `setMode('api')` from config.js

All API calls go through `js/core/api.js` which reads from `js/core/config.js`.

## Backend Architecture

### Application Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── core/
│   │   ├── config.py        # Settings (pydantic-settings)
│   │   └── database.py      # SQLAlchemy engine, session
│   ├── models/
│   │   └── __init__.py      # SQLAlchemy models
│   ├── schemas/
│   │   └── __init__.py      # Pydantic schemas
│   ├── api/
│   │   ├── __init__.py      # Router aggregation
│   │   └── v1/
│   │       ├── health.py    # Health check endpoint
│   │       ├── opportunities.py  # Opportunity endpoints
│   │       ├── matches.py   # Matching endpoint
│   │       └── search.py    # Full-text search endpoint
│   ├── services/
│   │   ├── opportunity_service.py  # Opportunity operations
│   │   ├── matching_service.py     # Profile matching (orchestrator)
│   │   ├── eligibility_engine.py   # Pure rule evaluation
│   │   ├── relevance_service.py    # Ranking (separate from eligibility)
│   │   ├── deadline_service.py     # Date classification
│   │   ├── profile_completeness.py # Interest-based completeness
│   │   ├── followup_service.py     # Smart follow-up suggestions
│   │   ├── import_service.py       # Data import pipeline
│   │   ├── search_service.py       # PostgreSQL search
│   │   └── quality_service.py      # Data quality checks
│   └── utils/
│       ├── seed_data.py     # Demo data seeding
│       ├── seed_real_data.py # Real data import script
│       └── real_data.py     # 40 real opportunities
├── tests/
│   ├── conftest.py          # Test configuration
│   ├── unit/
│   │   ├── test_eligibility.py  # Eligibility engine tests
│   │   └── test_phase6.py       # Phase 6 tests
│   └── api/
│       ├── test_api.py      # API endpoint tests
│       └── test_integration.py  # Integration tests
├── migrations/
│   ├── env.py               # Alembic environment
│   ├── script.py.mako       # Migration template
│   └── versions/
│       ├── 001_initial_schema.py  # Initial schema
│       └── 002_phase6.py     # Phase 6 tables
├── alembic.ini              # Alembic configuration
├── requirements.txt         # Python dependencies
└── .env.example             # Environment variables template
```

### Request Lifecycle

```
1. HTTP Request → FastAPI
2. Middleware (CORS, process time header)
3. Route matching
4. Dependency injection (DB session)
5. Schema validation (Pydantic)
6. Service layer (business logic)
7. Eligibility engine (rule evaluation)
8. Response serialization
9. HTTP Response
```

### Separation of Concerns

- **API Layer**: HTTP handling, validation, status codes
- **Service Layer**: Business logic orchestration
- **Model Layer**: Database queries, ORM operations
- **Eligibility Engine**: Pure rule evaluation (no DB dependency)

## Eligibility Engine Architecture

```
┌──────────────────┐
│   User Profile   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌──────────────────┐
│ Opportunity Rule │◄────│  Rule Store (DB)  │
│ (JSON structure) │     └──────────────────┘
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Rule Evaluator   │  ← Pure function: (profile, rule) → result
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Eligibility      │
│ Result           │  { status, matched, failed, verification_needed, explanation }
└──────────────────┘
```

Key principles:
- Rules are stored as structured JSON in the database
- The evaluator is a pure function — no side effects
- Every result includes a human-readable explanation
- Rules are versioned and auditable

## Deployment Architecture

### Development
```
Browser → localhost:3000 (frontend static files)
       → localhost:8000 (FastAPI + /api prefix)
       → localhost:5432 (PostgreSQL)
```

### Production
```
Browser → Nginx (serves frontend + reverse proxies API)
       → FastAPI (Gunicorn/Uvicorn)
       → PostgreSQL
```

### Data Flow: Profile to Results

```
Frontend (onboarding.js)
    ↓ serializeProfile()
    ↓ (camelCase → snake_case)
API Request: POST /api/v1/matches
    ↓
FastAPI Route (matches.py)
    ↓
MatchingService.match_profile()
    ├─→ _get_candidates()          # DB-level filtering
    ├─→ _load_rules()              # Load eligibility rules
    ├─→ evaluate_eligibility()     # Deterministic rule evaluation
    ├─→ calculate_relevance()      # Signal-based ranking
    ├─→ classify_deadline()        # Date classification
    ├─→ rank_results()             # Sort within eligibility groups
    ├─→ calculate_profile_completeness()  # Interest-based completeness
    └─→ identify_follow_ups()      # Smart follow-up suggestions
    ↓
MatchResponse
    ├─→ profile_summary
    ├─→ results[] (opportunity + eligibility + relevance + deadline)
    ├─→ counts (by eligibility status)
    ├─→ profile_completeness
    ├─→ follow_ups
    └─→ meta
    ↓
Frontend (results.js)
    ├─→ renderResultCard()         # Card with explanation
    ├─→ renderExplanation()        # "Why this matches" component
    ├─→ renderDeadlineBadge()      # Deadline status badge
    ├─→ renderFollowUps()          # Follow-up suggestions
    └─→ renderProfileCompleteness() # Progress bar
    ↓
Results Page
```

### Frontend Serving
- Static files served by Nginx in production
- During development, Python's `http.server` or Live Server
- No Node.js runtime dependency in production
