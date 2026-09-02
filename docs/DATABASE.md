# Database Specification

## Overview

Normalized PostgreSQL schema. SQLAlchemy ORM. Alembic migrations.

## Entity-Relationship Diagram

```
users ─────────┬──────────────────────────────────────────────┐
               │                                              │
               ▼                                              ▼
          profiles                                    saved_opportunities
               │                                              │
               ▼                                              │
       user_activity ─────────────────────────────────────────┤
                                                              │
opportunity_categories ─── opportunities ─────────────────────┘
               │              │
               │              ├── eligibility_rules
               │              │       └── eligibility_conditions
               │              │
               │              ├── benefits
               │              │
               │              ├── important_dates
               │              │
               │              ├── official_sources
               │              │
               │              └── documents
               │
               └── business_opportunities
                       └── business_scheme_links
```

## Tables

### users
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| email | VARCHAR(255) | Unique, indexed |
| password_hash | VARCHAR(255) | Bcrypt |
| full_name | VARCHAR(255) | |
| is_active | BOOLEAN | Default true |
| is_admin | BOOLEAN | Default false |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### profiles
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users, unique |
| date_of_birth | DATE | |
| state | VARCHAR(100) | Indian state name |
| district | VARCHAR(100) | Nullable |
| education_level | VARCHAR(50) | Enum |
| education_stream | VARCHAR(255) | Degree/stream name |
| category | VARCHAR(50) | General, SC, ST, OBC, etc. |
| employment_status | VARCHAR(50) | Student, Employed, etc. |
| has_business | BOOLEAN | |
| business_industry | VARCHAR(255) | |
| business_capital_range | VARCHAR(50) | e.g., "5L-10L" |
| interests | JSONB | Array of category slugs |
| completed | BOOLEAN | Onboarding complete |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### opportunity_categories
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| name | VARCHAR(100) | e.g., "Exams" |
| slug | VARCHAR(100) | URL-friendly, unique |
| description | TEXT | |
| icon | VARCHAR(100) | Icon identifier |
| color | VARCHAR(7) | Hex color code |
| sort_order | INTEGER | Display order |
| is_active | BOOLEAN | |
| created_at | TIMESTAMP | |

### opportunities
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| category_id | UUID | FK → opportunity_categories |
| name | VARCHAR(500) | Opportunity title |
| slug | VARCHAR(500) | URL-friendly, indexed |
| description | TEXT | Short description |
| full_description | TEXT | Rich content |
| type | VARCHAR(100) | Sub-type (e.g., exam type) |
| scope | VARCHAR(50) | National, State, Regional |
| state_availability | JSONB | Array of states, null = all |
| target_beneficiaries | TEXT | Who this is for |
| benefits | TEXT | What the user gets |
| required_documents | JSONB | Array of document names |
| application_process | TEXT | How to apply |
| application_url | VARCHAR(500) | Official application link |
| application_opening_date | DATE | |
| application_closing_date | DATE | |
| exam_date | DATE | For exams |
| status | VARCHAR(50) | Active, Closed, Upcoming, Draft |
| is_featured | BOOLEAN | |
| source_organization | VARCHAR(255) | |
| official_website_url | VARCHAR(500) | |
| official_notification_url | VARCHAR(500) | |
| official_guidelines_url | VARCHAR(500) | |
| verification_status | VARCHAR(50) | Verified, Unverified, Outdated |
| last_verified_date | DATE | |
| meta_title | VARCHAR(255) | SEO |
| meta_description | VARCHAR(500) | SEO |
| tags | JSONB | Array of strings |
| is_demo | BOOLEAN | Demo data flag |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

**Indexes:**
- slug (unique)
- category_id
- status
- state_availability (GIN)
- tags (GIN)
- tsvector on name + description (full-text search)

### eligibility_rules
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| rule_group | VARCHAR(100) | Logical grouping |
| description | TEXT | Human-readable rule |
| logic | VARCHAR(10) | AND, OR (for combining conditions) |
| is_active | BOOLEAN | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### eligibility_conditions
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| rule_id | UUID | FK → eligibility_rules |
| field | VARCHAR(100) | Profile field name |
| operator | VARCHAR(50) | Operator type |
| value | JSONB | Comparison value |
| value_type | VARCHAR(50) | string, number, date, boolean, list |
| group_name | VARCHAR(100) | For nested conditions |
| sort_order | INTEGER | |

**Operators:**
- `eq` - equals
- `neq` - not equals
- `gt` - greater than
- `gte` - greater than or equal
- `lt` - less than
- `lte` - less than or equal
- `in` - value in list
- `nin` - value not in list
- `contains` - string contains
- `before` - date before
- `after` - date after
- `between` - value in range

### benefits
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| title | VARCHAR(255) | |
| description | TEXT | |
| amount | VARCHAR(100) | If financial |
| sort_order | INTEGER | |

### important_dates
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| label | VARCHAR(255) | e.g., "Application Deadline" |
| date | DATE | |
| date_end | DATE | For ranges |
| is_tentative | BOOLEAN | |

### official_sources
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| label | VARCHAR(255) | e.g., "Official Website" |
| url | VARCHAR(500) | |
| type | VARCHAR(50) | website, application, notification, guidelines |
| is_primary | BOOLEAN | |

### source_snapshots
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| source_url | VARCHAR(500) | Original source URL |
| source_type | VARCHAR(50) | html, pdf, api, manual |
| retrieved_at | TIMESTAMP | When source was fetched |
| content_hash | VARCHAR(64) | SHA-256 of content |
| raw_content_path | VARCHAR(500) | Path to stored file |
| content_size_bytes | INTEGER | |
| content_type | VARCHAR(100) | MIME type |
| http_status | INTEGER | HTTP response status |
| extraction_status | VARCHAR(50) | pending, success, failed |
| extraction_notes | TEXT | |

### opportunity_versions
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| version_number | INTEGER | Sequential version |
| changed_at | TIMESTAMP | |
| changed_by | VARCHAR(255) | User or system |
| changed_fields | JSONB | List of changed field names |
| change_reason | TEXT | Why change was made |
| snapshot | JSONB | Full opportunity state |

**Unique constraint:** (opportunity_id, version_number)

### opportunity_reviews
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| review_status | VARCHAR(50) | pending, approved, rejected, needs_changes |
| reviewer_notes | TEXT | |
| reviewed_by | VARCHAR(255) | |
| reviewed_at | TIMESTAMP | |
| created_at | TIMESTAMP | |

### source_registry
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| domain | VARCHAR(255) | Unique, indexed |
| name | VARCHAR(255) | Organization name |
| source_type | VARCHAR(50) | central_gov, state_gov, department, agency, recruitment, scheme_portal |
| state | VARCHAR(100) | For state-specific sources |
| is_verified | BOOLEAN | |
| verified_at | TIMESTAMP | |
| website_url | VARCHAR(500) | |
| notes | TEXT | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### data_import_logs
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| import_batch | VARCHAR(255) | Batch identifier |
| import_type | VARCHAR(50) | manual, automated, csv, json |
| started_at | TIMESTAMP | |
| completed_at | TIMESTAMP | |
| status | VARCHAR(50) | running, completed, failed |
| total_records | INTEGER | |
| successful_records | INTEGER | |
| failed_records | INTEGER | |
| error_details | JSONB | |
| notes | TEXT | |

### documents
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| opportunity_id | UUID | FK → opportunities |
| name | VARCHAR(255) | Document name |
| description | TEXT | What this document is |
| is_mandatory | BOOLEAN | |
| sort_order | INTEGER | |

### business_opportunities
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| name | VARCHAR(500) | Business type name |
| slug | VARCHAR(500) | URL-friendly |
| industry | VARCHAR(255) | |
| description | TEXT | |
| full_description | TEXT | Rich content |
| estimated_investment_min | DECIMAL(12,2) | In INR |
| estimated_investment_max | DECIMAL(12,2) | In INR |
| equipment_requirements | TEXT | |
| space_requirements | TEXT | |
| skill_requirements | TEXT | |
| location_considerations | TEXT | |
| risk_notes | TEXT | |
| status | VARCHAR(50) | Active, Inactive, Draft |
| meta_title | VARCHAR(255) | SEO |
| meta_description | VARCHAR(500) | SEO |
| tags | JSONB | |
| is_demo | BOOLEAN | |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### business_scheme_links
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| business_id | UUID | FK → business_opportunities |
| opportunity_id | UUID | FK → opportunities (scheme) |
| relevance_description | TEXT | Why this scheme applies |
| sort_order | INTEGER | |

### saved_opportunities
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users |
| opportunity_id | UUID | FK → opportunities |
| saved_at | TIMESTAMP | |
| notes | TEXT | User notes |

**Unique constraint:** (user_id, opportunity_id)

### user_activity
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users |
| opportunity_id | UUID | FK → opportunities |
| activity_type | VARCHAR(50) | view, click_source, save |
| created_at | TIMESTAMP | |

**Indexes:** user_id + created_at

### notifications
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users |
| title | VARCHAR(255) | |
| body | TEXT | |
| type | VARCHAR(50) | deadline, update, reminder |
| is_read | BOOLEAN | |
| opportunity_id | UUID | FK → opportunities, nullable |
| created_at | TIMESTAMP | |

### audit_logs
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users, nullable |
| action | VARCHAR(100) | create, update, delete |
| entity_type | VARCHAR(100) | Table name |
| entity_id | UUID | Record ID |
| old_values | JSONB | Previous state |
| new_values | JSONB | New state |
| ip_address | VARCHAR(45) | |
| created_at | TIMESTAMP | |

## Enumerations

### Education Levels
```
below_10th, 10th, 12th, diploma, undergraduate, graduate, postgraduate, doctorate
```

### Categories
```
general, sc, st, obc, ews, ph, ex_servicemen
```

### Employment Status
```
student, employed, self_employed, unemployed, retired, homemaker
```

### Opportunity Status
```
active, closed, upcoming, draft
```

### Verification Status
```
verified, unverified, outdated, pending
```

## Indexes (Additional)

- `opportunities` GIN index on `state_availability` for JSONB array contains queries
- `opportunities` GIN index on `tags` for tag search
- `opportunities` GIN index on full-text search vector
- `profiles` index on `state` for geographic filtering
- `eligibility_conditions` composite index on `(rule_id, field)`
- `saved_opportunities` unique constraint on `(user_id, opportunity_id)`

---

## Phase 9A Tables (Admin)

### admin_users
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| email | VARCHAR(255) | UNIQUE, NOT NULL, INDEX |
| hashed_password | VARCHAR(255) | NOT NULL |
| display_name | VARCHAR(100) | |
| role | VARCHAR(20) | DEFAULT 'reviewer' |
| is_active | BOOLEAN | DEFAULT true |
| created_at | DATETIME | SERVER DEFAULT |
| updated_at | DATETIME | ON UPDATE |

### audit_logs
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FK → admin_users.id |
| action | VARCHAR(50) | NOT NULL |
| entity_type | VARCHAR(50) | NOT NULL |
| entity_id | UUID | |
| old_value | JSONB | |
| new_value | JSONB | |
| created_at | DATETIME | SERVER DEFAULT |

## Phase 9B Tables (Public Users)

### users
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| email | VARCHAR(255) | UNIQUE, NOT NULL, INDEX |
| hashed_password | VARCHAR(255) | NOT NULL |
| display_name | VARCHAR(100) | |
| is_active | BOOLEAN | DEFAULT true |
| created_at | DATETIME | SERVER DEFAULT |
| updated_at | DATETIME | ON UPDATE |

### user_profiles
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FK → users.id, UNIQUE, CASCADE DELETE |
| interests | JSONB | DEFAULT [] |
| date_of_birth | DATE | |
| gender | VARCHAR(20) | |
| state | VARCHAR(100) | |
| district | VARCHAR(100) | |
| education_level | VARCHAR(50) | |
| category | VARCHAR(30) | |
| employment_status | VARCHAR(30) | |
| occupation | VARCHAR(100) | |
| annual_income | VARCHAR(30) | |
| business_industries | JSONB | |
| business_stage | VARCHAR(30) | |
| business_capital | VARCHAR(30) | |
| has_business | BOOLEAN | |
| profile_completeness | INTEGER | DEFAULT 0 |
| last_match_at | DATETIME | |
| created_at | DATETIME | SERVER DEFAULT |
| updated_at | DATETIME | ON UPDATE |

### Indexes (Phase 9B)
- `users` unique constraint on `email`
- `user_profiles` unique constraint on `user_id`
- `user_profiles` FK index on `user_id`

### saved_opportunities
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FK → users.id, CASCADE DELETE |
| opportunity_id | UUID | FK → opportunities.id, CASCADE DELETE |
| created_at | DATETIME | SERVER DEFAULT |
| updated_at | DATETIME | ON UPDATE |

Unique constraint: `(user_id, opportunity_id)`

### Indexes (Phase 9B.2)
- `saved_opportunities` FK index on `user_id`
