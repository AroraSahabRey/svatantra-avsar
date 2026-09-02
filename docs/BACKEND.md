# Backend Documentation

## Overview

The backend is built with Python, FastAPI, SQLAlchemy, and PostgreSQL. It provides the API for the स्वतंत्र AVSAR platform.

## Technology Stack

- **Framework**: FastAPI
- **ORM**: SQLAlchemy (async)
- **Database**: PostgreSQL with asyncpg
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Testing**: pytest, pytest-asyncio, httpx

## Directory Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── core/
│   │   ├── config.py        # Settings from environment variables
│   │   └── database.py      # SQLAlchemy engine and session
│   ├── models/
│   │   └── __init__.py      # SQLAlchemy models
│   ├── schemas/
│   │   └── __init__.py      # Pydantic schemas
│   ├── api/
│   │   ├── __init__.py      # Router aggregation
│   │   └── v1/
│   │       ├── health.py    # Health check endpoint
│   │       ├── opportunities.py  # Opportunity endpoints
│   │       └── matches.py   # Matching endpoint
│   ├── services/
│   │   ├── __init__.py
│   │   ├── opportunity_service.py  # Opportunity operations
│   │   ├── matching_service.py     # Profile matching
│   │   └── eligibility_engine.py   # Pure rule evaluation
│   └── utils/
│       └── seed_data.py     # Demo data seeding
├── tests/
│   ├── conftest.py          # Test configuration
│   ├── unit/
│   │   └── test_eligibility.py  # Eligibility engine tests
│   └── api/
│       └── test_api.py      # API endpoint tests
├── migrations/
│   ├── env.py               # Alembic environment
│   ├── script.py.mako       # Migration template
│   └── versions/            # Migration files
├── alembic.ini              # Alembic configuration
├── requirements.txt         # Python dependencies
└── .env.example             # Environment variables template
```

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 15+

### Clean Install (New Developer)

For a fresh clone, follow these steps exactly:

```bash
# 1. Clone repository
git clone <repo-url>
cd india-opportunity-engine

# 2. Backend setup
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt

# 3. Create database
psql -U postgres -c "CREATE DATABASE india_opportunity_engine;"

# 4. Configure environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# 5. Run migration (creates all tables)
alembic upgrade head

# 6. Seed demo data (9 opportunities with eligibility rules)
python -m app.utils.seed_data

# 7. Start backend
uvicorn app.main:app --reload --port 8000
```

### Verify Installation

```bash
# Check health
curl http://localhost:8000/api/health
# Expected: {"status": "ok"}

# Check categories
curl http://localhost:8000/api/v1/categories
# Expected: 3 categories (exams, schemes, business)

# Check opportunities
curl http://localhost:8000/api/v1/opportunities
# Expected: 9 demo opportunities

# Check matching
curl -X POST http://localhost:8000/api/v1/matches \
  -H "Content-Type: application/json" \
  -d '{"profile": {"interests": ["exams"], "education_level": "graduate", "date_of_birth": "2000-01-01"}}'
# Expected: Matched opportunities with eligibility results
```

## API Endpoints

### Health Check

```
GET /api/health
```

Response:
```json
{
    "status": "ok"
}
```

### Categories

```
GET /api/v1/categories
```

Response:
```json
[
    {
        "id": "uuid",
        "name": "Competitive Exams",
        "slug": "exams",
        "description": "...",
        "icon": "📝",
        "color": "#7c3aed",
        "sort_order": 1,
        "is_active": true
    }
]
```

### Opportunities

```
GET /api/v1/opportunities
GET /api/v1/opportunities?category=exams
GET /api/v1/opportunities?state=Punjab
GET /api/v1/opportunities?search=SSC
GET /api/v1/opportunities?page=1&per_page=20
```

Query Parameters:
- `category` (string): Filter by category slug
- `state` (string): Filter by state
- `search` (string): Search in name, description, organization
- `page` (int): Page number (default: 1)
- `per_page` (int): Items per page (default: 20, max: 100)

Response:
```json
{
    "items": [...],
    "total": 45,
    "page": 1,
    "per_page": 20,
    "pages": 3
}
```

### Single Opportunity

```
GET /api/v1/opportunities/{slug}
```

Response:
```json
{
    "id": "uuid",
    "name": "SSC Combined Graduate Level Examination",
    "slug": "ssc-cgl-demo",
    "description": "...",
    "category": {...},
    "official_sources": [...],
    "important_dates": [...],
    "benefits_list": [...],
    "documents": [...],
    "verification_status": "unverified",
    "is_demo": true
}
```

### Matching

```
POST /api/v1/matches
```

Request:
```json
{
    "profile": {
        "interests": ["exams", "schemes"],
        "date_of_birth": "2000-01-01",
        "state": "Punjab",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "student"
    }
}
```

Response:
```json
{
    "profile_summary": {
        "interests": ["exams", "schemes"],
        "state": "Punjab",
        "education_level": "graduate",
        "category": "general"
    },
    "results": [
        {
            "opportunity": {...},
            "eligibility": {
                "status": "likely_match",
                "matched": true,
                "confidence": "high",
                "reasons": [...],
                "failed_requirements": [...],
                "unknown_requirements": [...],
                "explanation": "..."
            }
        }
    ],
    "meta": {
        "total": 5,
        "matched": 3
    }
}
```

## Eligibility Engine

The eligibility engine is a pure, deterministic service that evaluates profiles against structured rules.

### Core Principles

1. **Deterministic**: Same inputs always produce same output
2. **Transparent**: Every result includes explanation
3. **No AI judgment**: Rules are evaluated programmatically
4. **Graceful**: Handles missing data gracefully

### Supported Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `eq` | Equals | `state eq "Punjab"` |
| `neq` | Not equals | `category neq "SC"` |
| `gt` | Greater than | `age gt 18` |
| `gte` | Greater than or equal | `age gte 18` |
| `lt` | Less than | `age lt 30` |
| `lte` | Less than or equal | `age lte 30` |
| `in` | Value in list | `education_level in ["graduate", "postgraduate"]` |
| `nin` | Value not in list | `employment_status nin ["retired"]` |
| `contains` | String contains | `education_stream contains "commerce"` |
| `before` | Date before | `dob before "2005-01-01"` |
| `after` | Date after | `dob after "1990-01-01"` |
| `between` | Value in range | `age between [18, 30]` |

### Missing Values

Missing profile fields are treated as **unknown**, not as **failed**.

Example:
- Rule: `income <= 500000`
- Profile: `income = null`
- Result: `INSUFFICIENT_INFORMATION`

### Status Values

| Status | Meaning |
|--------|---------|
| `likely_match` | All critical conditions matched |
| `potential_match` | Some conditions matched, some need verification |
| `not_matched` | Critical conditions not met |
| `insufficient_information` | Missing required information |

### Usage

```python
from app.services.eligibility_engine import evaluate_eligibility

profile = {
    "age": 21,
    "state": "Punjab",
    "education_level": "graduate",
}

rules = [
    {
        "id": "rule1",
        "logic": "AND",
        "conditions": [
            {"field": "age", "operator": "gte", "value": 18},
            {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"]},
        ],
    }
]

result = evaluate_eligibility(profile, rules)
print(result.status)  # "likely_match"
```

## Testing

### Run All Tests

```bash
pytest
```

### Run with Coverage

```bash
pytest --cov=app
```

### Run Specific Test File

```bash
pytest tests/unit/test_eligibility.py
pytest tests/api/test_api.py
```

### Test Categories

- **Unit tests**: Test eligibility engine logic
- **API tests**: Test HTTP endpoints

## Database Migrations

### Create Migration

```bash
alembic revision --autogenerate -m "description"
```

### Apply Migration

```bash
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1
```

### View Migration History

```bash
alembic history
```

## Seed Data

The seed script creates demo opportunities for testing:

- 3 exam demos (SSC CGL, IBPS PO, UPSC CSE)
- 3 scheme demos (PM-KISAN, PMMJ, Stand-Up India)
- 3 business demos (Food Processing, Retail, Tech Startup)

Each demo includes:
- Structured eligibility rules
- Category assignment
- Official source placeholders
- `is_demo = true` flag

### Run Seed Script

```bash
python -m app.utils.seed_data
```

## Error Handling

All errors follow a consistent format:

```json
{
    "detail": "Error message"
}
```

Validation errors return 422 with detailed field-level errors.

## Logging

Request logging includes:
- HTTP method
- Endpoint path
- Response status code
- Processing time

Sensitive data (passwords, IDs) is never logged.

## CORS Configuration

CORS is configured via environment variables:

```env
CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]
```

Development allows localhost origins. Production should use specific domains.
