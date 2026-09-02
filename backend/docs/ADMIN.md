# Admin Dashboard & Management

## Overview

Phase 9A implements a secure internal admin dashboard for managing opportunity data, eligibility rules, verification workflows, and content. This is an internal tool — not public-facing.

## Architecture

### Components

| Component | Location | Purpose |
|-----------|----------|---------|
| AdminUser model | `app/models/__init__.py` | Admin user accounts with roles |
| AuditLog model | `app/models/__init__.py` | Action audit trail |
| Auth module | `app/core/auth.py` | Password hashing, JWT, RBAC dependencies |
| Admin auth routes | `app/api/v1/admin_auth.py` | Login, user management |
| Admin CRUD routes | `app/api/v1/admin.py` | Opportunity management, rules, reviews |
| Admin guide routes | `app/api/v1/admin_guides.py` | Guide management |
| Admin page routes | `app/api/v1/admin_pages.py` | Server-rendered admin pages |
| Rule validator | `app/services/rule_validator.py` | Eligibility rule validation |
| Audit service | `app/services/audit_service.py` | Audit log recording |
| Admin seed script | `app/utils/seed_admin.py` | Create initial admin user |
| Admin templates | `app/templates/admin/` | Jinja2 templates for admin UI |

### Database Tables

| Table | Purpose |
|-------|---------|
| `admin_users` | Admin accounts (username, email, hashed_password, role, is_active) |
| `audit_logs` | Action audit trail (timestamp, admin, action, resource, result) |

### Migration

`migrations/versions/003_phase9a_admin.py` — creates `admin_users` and `audit_logs` tables.

## Authentication

### Setup

1. Set environment variables:
```bash
ADMIN_USERNAME=admin
ADMIN_EMAIL=admin@indiaopportunityengine.in
ADMIN_PASSWORD=your-secure-password
ADMIN_ROLE=admin
```

2. Run the seed script:
```bash
python -m app.utils.seed_admin
```

3. Login at `/admin/login`

### JWT Tokens

- Tokens expire after 30 minutes (configurable via `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`)
- Tokens are stored in localStorage as `ioe_admin_token`
- Tokens include user ID and role in the payload
- All admin API requests require `Authorization: Bearer <token>` header

### Password Security

- Passwords are hashed using bcrypt (via passlib)
- Minimum password length: 8 characters
- Passwords are never stored in plaintext
- Passwords are never returned in API responses

## Roles & Permissions

### Roles

| Role | Level | Description |
|------|-------|-------------|
| `admin` | 3 | Full access to everything |
| `editor` | 2 | Can create/edit opportunities, guides, rules |
| `reviewer` | 1 | Can review/verify opportunities, read-only for most resources |

### Permission Matrix

| Permission | Admin | Editor | Reviewer |
|------------|-------|--------|----------|
| `opportunities:read` | ✓ | ✓ | ✓ |
| `opportunities:write` | ✓ | ✓ | — |
| `opportunities:publish` | ✓ | — | — |
| `opportunities:delete` | ✓ | — | — |
| `rules:read` | ✓ | ✓ | ✓ |
| `rules:write` | ✓ | ✓ | — |
| `guides:read` | ✓ | ✓ | ✓ |
| `guides:write` | ✓ | ✓ | — |
| `guides:publish` | ✓ | ✓ | — |
| `sources:read` | ✓ | ✓ | ✓ |
| `sources:write` | ✓ | ✓ | — |
| `reviews:read` | ✓ | ✓ | ✓ |
| `reviews:write` | ✓ | — | ✓ |
| `audit:read` | ✓ | — | — |
| `users:read` | ✓ | — | — |
| `users:write` | ✓ | — | — |
| `dashboard:read` | ✓ | ✓ | ✓ |

## Admin Pages

| URL | Description |
|-----|-------------|
| `/admin/login` | Login page |
| `/admin` | Dashboard with stats |
| `/admin/opportunities` | Opportunity list with filters |
| `/admin/opportunities/new` | Create new opportunity |
| `/admin/opportunities/<id>` | Edit opportunity |
| `/admin/guides` | Guide management |
| `/admin/reviews` | Review queue |
| `/admin/audit` | Audit log viewer |

## Opportunity Management

### Pipeline Workflow

```
DRAFT → NEEDS_REVIEW → VERIFIED → PUBLISHED
                                    ↓
                              NEEDS_REVIEW (when outdated)
                                    ↓
                               REJECTED or ARCHIVED
```

### Validation Before Publishing

An opportunity cannot be published if:
- Name is missing
- Source organization is missing
- Official website URL is missing
- Pipeline status is "rejected"

### Version History

Every change to an opportunity creates a version record with:
- Version number (incremented on each change)
- Who made the change
- Which fields changed
- Reason for change
- Snapshot of changed values

### Audit Logging

All admin actions are recorded with:
- Timestamp
- Admin user (ID and username)
- Action type (e.g., `opportunity_published`)
- Resource type and ID
- Result (success/failure)
- Additional details (changed fields, reasons, etc.)

## Eligibility Rule Editor

### Supported Operators

| Operator | Value Type | Description |
|----------|-----------|-------------|
| `eq` | any | Equals |
| `neq` | any | Not equals |
| `gt` | number | Greater than |
| `gte` | number | Greater than or equal |
| `lt` | number | Less than |
| `lte` | number | Less than or equal |
| `in` | list | Value in list |
| `nin` | list | Value not in list |
| `contains` | any | Contains value |
| `before` | date | Date before |
| `after` | date | Date after |
| `between` | list (2 items) | Value between two bounds |

### Supported Fields

`age`, `state`, `education_level`, `category`, `employment_status`, `has_business`, `business_stage`, `business_industries`, `business_capital`, `interests`, `date_of_birth`

### Rule Safety

- All rules are validated before saving
- Invalid field names, operators, or value types are rejected
- Rules cannot contain arbitrary code
- Human-readable preview is generated automatically

## Security Measures

- JWT-based authentication (no cookies for API)
- Bcrypt password hashing
- Role-based access control (RBAC)
- Admin credentials loaded from environment variables (not hardcoded)
- Audit logging for all admin actions
- Public API never exposes admin data (no password hashes, no audit logs, no internal notes)
- Admin routes return 401/403 for unauthorized access
- CSRF protection via token-based auth
- Input validation on all admin forms

## Testing

Run admin tests:
```bash
python -m pytest tests/unit/test_admin.py -v
```

57 tests covering:
- Password hashing (5 tests)
- JWT tokens (4 tests)
- RBAC (8 tests)
- Rule validation (13 tests)
- Human-readable rules (9 tests)
- Audit actions (5 tests)
- Allowed fields/operators (3 tests)
- Public/private separation (3 tests)
- Edge cases (6 tests)

## API Endpoints

### Auth
- `POST /api/admin/auth/login` — Login
- `GET /api/admin/auth/me` — Current user
- `GET /api/admin/auth/users` — List users (admin)
- `POST /api/admin/auth/users` — Create user (admin)
- `PUT /api/admin/auth/users/<id>` — Update user (admin)

### Opportunities
- `GET /api/admin/opportunities` — List (with filters)
- `GET /api/admin/opportunities/<id>` — Get detail
- `POST /api/admin/opportunities` — Create
- `PUT /api/admin/opportunities/<id>` — Update
- `POST /api/admin/opportunities/<id>/publish` — Publish
- `POST /api/admin/opportunities/<id>/unpublish` — Unpublish
- `POST /api/admin/opportunities/<id>/archive` — Archive (admin)
- `POST /api/admin/opportunities/<id>/review` — Submit review
- `POST /api/admin/opportunities/<id>/rules` — Create rule
- `PUT /api/admin/opportunities/rules/<id>` — Update rule
- `GET /api/admin/opportunities/<id>/versions` — Version history
- `GET /api/admin/opportunities/admin/dashboard-stats` — Dashboard stats

### Guides
- `GET /api/admin/guides` — List
- `GET /api/admin/guides/<id>` — Get
- `POST /api/admin/guides` — Create
- `PUT /api/admin/guides/<id>` — Update
- `POST /api/admin/guides/<id>/publish` — Publish
- `POST /api/admin/guides/<id>/unpublish` — Unpublish
