# API Specification

## Base URL

```
Development: http://localhost:8000/api/v1
Production:  https://api.yourdomain.com/api/v1
```

## Authentication

All authenticated endpoints require:
```
Authorization: Bearer <access_token>
```

Token format: JWT with `sub` (user_id), `exp`, `iat`.

## Response Format

### Success
```json
{
  "success": true,
  "data": { ... }
}
```

### Success (Paginated)
```json
{
  "success": true,
  "data": {
    "items": [ ... ],
    "total": 150,
    "page": 1,
    "per_page": 20,
    "pages": 8
  }
}
```

### Error
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": [
      { "field": "email", "message": "Invalid email format" }
    ]
  }
}
```

## Profile API Contract

### Canonical Profile Schema (snake_case)

This is the **single source of truth** for profile field names in the API:

```json
{
    "interests": ["exams", "schemes"],
    "date_of_birth": "2005-01-15",
    "state": "Punjab",
    "district": "Amritsar",
    "education_level": "undergraduate",
    "education_stream": "B.Com",
    "category": "general",
    "employment_status": "student",
    "has_business": false,
    "business_stage": null,
    "business_industries": [],
    "business_capital": null
}
```

### Field Definitions

| Field | Type | Required | Valid Values |
|-------|------|----------|--------------|
| `interests` | array | Yes | `["exams", "schemes", "business"]` |
| `date_of_birth` | string | No | ISO 8601 date (YYYY-MM-DD) |
| `state` | string | No | Indian state name |
| `district` | string | No | District name |
| `education_level` | string | No | `below_10th`, `10th`, `12th`, `diploma`, `undergraduate`, `graduate`, `postgraduate`, `doctorate` |
| `education_stream` | string | No | Free text (e.g., "B.Com", "B.Sc") |
| `category` | string | No | `general`, `obc`, `sc`, `st`, `ews`, `ph`, `ex_servicemen` |
| `employment_status` | string | No | `student`, `employed`, `self_employed`, `business_owner`, `looking_for_work`, `other` |
| `has_business` | boolean | No | `true`, `false` |
| `business_stage` | string | No | `exploring`, `planning`, `operating`, `expanding` |
| `business_industries` | array | No | `["food", "manufacturing", "retail", "services", "technology", "education", "healthcare", "other"]` |
| `business_capital` | string | No | `under_1l`, `1l_5l`, `5l_10l`, `10l_25l`, `25l_plus` |

### Frontend-to-Backend Field Mapping

The frontend uses camelCase internally but serializes to snake_case before API calls:

| Frontend (camelCase) | Backend (snake_case) |
|---------------------|---------------------|
| `dateOfBirth` | `date_of_birth` |
| `education` | `education_level` |
| `educationStream` | `education_stream` |
| `employmentStatus` | `employment_status` |
| `hasBusiness` | `has_business` |
| `businessStage` | `business_stage` |
| `businessIndustries` | `business_industries` |
| `businessCapital` | `business_capital` |

The serialization function is in `frontend/js/core/config.js`: `serializeProfile()`.

---

## Endpoints

### Authentication

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | No | Register new user |
| POST | `/auth/login` | No | Login |
| GET | `/auth/me` | Yes | Get current user |
| POST | `/auth/refresh` | Yes | Refresh token |

### Profile

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/profile` | Yes | Get current user's profile |
| POST | `/profile` | Yes | Create/update profile |
| PUT | `/profile` | Yes | Full profile update |
| DELETE | `/profile` | Yes | Delete profile |

### Opportunities

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/opportunities` | No | List opportunities (paginated, filterable) |
| GET | `/opportunities/{slug}` | No | Get opportunity by slug |
| GET | `/opportunities/{id}` | No | Get opportunity by ID |

### Exams

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/exams` | No | List exams (paginated, filterable) |
| GET | `/exams/{slug}` | No | Get exam by slug |

### Schemes

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/schemes` | No | List schemes (paginated, filterable) |
| GET | `/schemes/{slug}` | No | Get scheme by slug |

### Business Opportunities

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/businesses` | No | List business opportunities |
| GET | `/businesses/{slug}` | No | Get business by slug |

### Eligibility

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/eligibility/check` | No* | Check eligibility for opportunities |
| POST | `/eligibility/batch` | No* | Check eligibility for many opportunities |

*Can work with profile data in request or user's saved profile.

### Recommendations

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/recommendations` | Yes | Get personalized recommendations |

### Saved Opportunities

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/saved` | Yes | List saved opportunities |
| POST | `/saved` | Yes | Save an opportunity |
| DELETE | `/saved/{id}` | Yes | Remove saved opportunity |

### Search

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/search?q=...` | No | Global search |

### Admin

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/admin/opportunities` | Admin | List all opportunities |
| POST | `/admin/opportunities` | Admin | Create opportunity |
| PUT | `/admin/opportunities/{id}` | Admin | Update opportunity |
| DELETE | `/admin/opportunities/{id}` | Admin | Delete/deactivate |
| POST | `/admin/opportunities/{id}/rules` | Admin | Add eligibility rules |
| PUT | `/admin/rules/{id}` | Admin | Update rule |
| DELETE | `/admin/rules/{id}` | Admin | Delete rule |
| POST | `/admin/opportunities/{id}/sources` | Admin | Add official source |
| PUT | `/admin/sources/{id}` | Admin | Update source |
| POST | `/admin/opportunities/{id}/dates` | Admin | Add important date |
| POST | `/admin/opportunities/{id}/benefits` | Admin | Add benefit |
| POST | `/admin/opportunities/{id}/documents` | Admin | Add document |
| PUT | `/admin/opportunities/{id}/verify` | Admin | Record verification |
| GET | `/admin/categories` | Admin | List categories |
| POST | `/admin/categories` | Admin | Create category |
| PUT | `/admin/categories/{id}` | Admin | Update category |

---

## Detailed Endpoint Specifications

### POST /auth/register

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "email": "user@example.com",
    "full_name": "John Doe",
    "access_token": "jwt_token",
    "token_type": "bearer"
  }
}
```

### POST /auth/login

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access_token": "jwt_token",
    "token_type": "bearer",
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "full_name": "John Doe"
    }
  }
}
```

### POST /profile

**Request:**
```json
{
  "date_of_birth": "2003-05-15",
  "state": "Punjab",
  "district": "Amritsar",
  "education_level": "graduate",
  "education_stream": "B.Com",
  "category": "general",
  "employment_status": "student",
  "has_business": false,
  "interests": ["exams", "schemes", "business"],
  "completed": true
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "date_of_birth": "2003-05-15",
    "state": "Punjab",
    "education_level": "graduate",
    "education_stream": "B.Com",
    "category": "general",
    "completed": true,
    "age": 23
  }
}
```

### GET /opportunities

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `page` | int | 1 | Page number |
| `per_page` | int | 20 | Items per page (max 100) |
| `category` | string | - | Category slug |
| `status` | string | - | active, upcoming, closed |
| `state` | string | - | Filter by state |
| `education` | string | - | Filter by education level |
| `search` | string | - | Full-text search |
| `sort` | string | created_at | Sort field |
| `order` | string | desc | Sort order |

**Response:**
```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "uuid",
        "name": "UPSC Civil Services Examination",
        "slug": "upsc-civil-services-examination",
        "category": {
          "name": "Exams",
          "slug": "exams",
          "color": "#7c3aed"
        },
        "description": "...",
        "status": "active",
        "application_closing_date": "2026-03-31",
        "scope": "national",
        "tags": ["upsc", "civil-services"]
      }
    ],
    "total": 45,
    "page": 1,
    "per_page": 20,
    "pages": 3
  }
}
```

### POST /matches

Match a profile against opportunities. Returns personalized results with eligibility, relevance ranking, deadline classification, and follow-up suggestions.

**Request:**
```json
{
  "profile": {
    "interests": ["exams", "schemes"],
    "date_of_birth": "2000-01-15",
    "state": "Punjab",
    "education_level": "graduate",
    "category": "general"
  },
  "categories": ["exams", "schemes"]
}
```

**Query Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `categories` | list | Filter by category slugs |

**Response:**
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
      "opportunity": {
        "id": "uuid",
        "name": "SSC Combined Graduate Level Examination",
        "slug": "ssc-cgl-2026",
        "category": { "name": "Competitive Exams", "slug": "exams" },
        "description": "...",
        "source_organization": "Staff Selection Commission",
        "official_sources": [...]
      },
      "eligibility": {
        "status": "likely_match",
        "matched": true,
        "confidence": "high",
        "reasons": [
          {"field": "age", "passed": true, "message": "Your age (26) meets the minimum requirement."},
          {"field": "education_level", "passed": true, "message": "Your education level meets the requirement."}
        ],
        "failed_requirements": [],
        "unknown_requirements": [],
        "explanation": "Based on the information you provided, you may be eligible for this opportunity."
      },
      "relevance": {
        "score": 0.85,
        "reasons": [
          {"type": "category_interest", "text": "Matches your interest in Competitive Exams"},
          {"type": "state_match", "text": "Available in Punjab"},
          {"type": "education_match", "text": "Matches your education level"}
        ]
      },
      "deadline": {
        "status": "open",
        "label": "Open",
        "detail": "Closes on 15 Apr 2026 (30 days left)",
        "days_remaining": 30
      }
    }
  ],
  "counts": {
    "likely_match": 5,
    "potential_match": 3,
    "insufficient_information": 2,
    "not_matched": 10,
    "total": 20
  },
  "profile_completeness": {
    "percentage": 75.0,
    "filled_fields": ["interests", "date_of_birth", "state", "education_level"],
    "missing_fields": [
      {"field": "category", "display": "Category (SC/ST/OBC etc.)", "weight": 2.0}
    ],
    "category_breakdown": {
      "exams": 80.0,
      "schemes": 60.0
    }
  },
  "follow_ups": {
    "suggestions": [
      {
        "field": "category",
        "label": "Category (SC/ST/OBC etc.)",
        "impact": 3,
        "opportunity_count": 3,
        "message": "Adding category could help check 3 more opportunities."
      }
    ],
    "message": "Add category to discover more opportunities.",
    "unlock_count": 3
  },
  "meta": {
    "total_evaluated": 40,
    "total_visible": 10,
    "hidden_not_matched": 10
  }
}
```

**Eligibility Statuses:**
| Status | Description |
|--------|-------------|
| `likely_match` | All known requirements pass |
| `potential_match` | Some requirements pass, some unknown |
| `insufficient_information` | Critical information missing |
| `not_matched` | Known requirement fails (hidden by default) |

**Deadline Statuses:**
| Status | Description |
|--------|-------------|
| `open` | Applications being accepted |
| `upcoming` | Applications not yet open |
| `closing_soon` | Closing within 7 days |
| `closed` | Past deadline |
| `date_unknown` | No date information |

### GET /search

Full-text search across opportunities with relevance ranking.

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `q` | string | required | Search query (min 1 char) |
| `category` | string | - | Filter by category slug |
| `state` | string | - | Filter by state |
| `page` | int | 1 | Page number |
| `per_page` | int | 20 | Results per page (max 100) |
| `relevance` | bool | true | Use relevance ranking |

**Response:**
```json
{
  "items": [
    {
      "id": "uuid",
      "name": "SSC Combined Graduate Level Examination",
      "slug": "ssc-cgl-2026",
      "category": {
        "name": "Competitive Exams",
        "slug": "exams",
        "color": "#7c3aed"
      },
      "description": "Recruitment to Group B and Group C posts...",
      "source_organization": "Staff Selection Commission",
      "official_sources": [
        {
          "label": "SSC Official Website",
          "url": "https://ssc.nic.in",
          "type": "website",
          "is_primary": true
        }
      ],
      "pipeline_status": "published"
    }
  ],
  "total": 15,
  "page": 1,
  "per_page": 20,
  "pages": 1
}
```

**Search behavior:**
- Searches across `name`, `description`, and `source_organization` fields
- Case-insensitive matching with ILIKE
- Relevance ranking prioritizes title matches over description matches
- Only returns opportunities with `pipeline_status=published` or `is_demo=true`

### POST /admin/opportunities

**Request:**
```json
{
  "category_id": "uuid",
  "name": "SSC Combined Graduate Level",
  "description": "...",
  "full_description": "...",
  "type": "competitive_exam",
  "scope": "national",
  "education_level": "graduate",
  "min_age": 18,
  "max_age": 30,
  "status": "active",
  "source_organization": "Staff Selection Commission",
  "official_website_url": "https://ssc.nic.in",
  "official_notification_url": "...",
  "application_url": "...",
  "is_featured": true
}
```

---

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid input data |
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource already exists |
| `RATE_LIMITED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |

## Rate Limiting

- Anonymous: 60 requests/minute
- Authenticated: 120 requests/minute
- Admin: 300 requests/minute

## Pagination

All list endpoints support:
- `page` (default: 1)
- `per_page` (default: 20, max: 100)

Response includes: `total`, `page`, `per_page`, `pages`

---

## Public User Endpoints (Phase 9B.1)

Base: `/api` (NOT `/api/v1`)

### Authentication

#### Register
```
POST /api/auth/register
Body: { "email": "user@example.com", "password": "SecurePass1", "confirm_password": "SecurePass1", "display_name": "Optional" }
Response: 201 { "id": "...", "email": "...", "display_name": "...", "is_active": true, "created_at": "..." }
```
- Password: 8+ chars, 1 uppercase, 1 digit
- Creates empty UserProfile automatically
- Sets `svatantra_session` HTTP-only cookie

#### Login
```
POST /api/auth/login
Body: { "email": "user@example.com", "password": "SecurePass1" }
Response: 200 { "id": "...", "email": "...", "display_name": "...", "is_active": true }
```
- Sets `svatantra_session` cookie
- 401 on invalid credentials

#### Logout
```
POST /api/auth/logout
Response: 200 { "message": "Logged out" }
```

#### Current User
```
GET /api/auth/me
Response: 200 { "id": "...", "email": "...", "display_name": "...", "is_active": true }
```
- 401 if not authenticated

### Profile

#### Get Profile
```
GET /api/profile
Response: 200 { "interests": [], "state": null, "education_level": null, ... }
```

#### Update Profile
```
PUT /api/profile
Body: { "interests": ["exams"], "state": "Maharashtra", "education_level": "graduate" }
Response: 200 { ... }
```
- Partial updates supported

#### Profile Completeness
```
GET /api/profile/completeness
Response: 200 { "percentage": 40, "missing_fields": ["state", "category"], "filled_fields": ["interests", "education_level"] }
```

#### Match with Saved Profile
```
POST /api/profile/match
Response: 200 { "results": [...], "meta": { "total": 34, "matched": 5, ... } }
```

#### Change Password
```
POST /api/profile/change-password
Body: { "current_password": "OldPass1", "new_password": "NewPass2", "confirm_password": "NewPass2" }
Response: 200 { "message": "Password updated" }
```

#### Delete Account
```
DELETE /api/profile/account
Response: 204 (no content)
```

### SSR Pages (noindex)

| Route | Description |
|-------|-------------|
| `/register` | Registration form |
| `/login` | Login form |
| `/dashboard` | User dashboard |
| `/profile` | Profile edit form |

---

## Saved Opportunities

### Save Opportunity
```
POST /api/saved/{opportunity_id}
Response: 201 (new) or 200 (idempotent — already saved)
```

### Unsave Opportunity
```
DELETE /api/saved/{opportunity_id}
Response: 200 (always — idempotent)
```

### List Saved
```
GET /api/saved?category=exams&sort=saved_desc&limit=20&offset=0
Response: 200 {
  "items": [{
    "id": "...", "opportunity_id": "...", "created_at": "...",
    "opportunity": {...}, "deadline_state": "open",
    "deadline_label": "Open", "saved_after_update": false
  }],
  "total": 5, "page": 1, "limit": 20
}
```

### Check Saved
```
GET /api/saved/check/{opportunity_id}
Response: 200 { "saved": true }
```

### Saved Count
```
GET /api/saved/count
Response: 200 { "count": 3 }
```
