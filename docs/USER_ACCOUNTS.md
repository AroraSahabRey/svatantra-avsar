# User Accounts & Persistent Profiles

Phase 9B.1 — Public user registration, authentication, profile persistence, and account management.

## Overview

Public users can create free accounts to save their profile and get personalized matching across sessions. This is separate from the admin dashboard (different auth, different models, different security domains).

### Key Concepts

- **Separation from admin**: Public users and admin users are completely separate models, tables, and auth systems
- **Profile persistence**: Saved profiles replace localStorage — matching uses database-stored preferences
- **Privacy-first**: Only collects what's needed for matching; never collects phone, Aadhaar, PAN, bank info
- **Session-based auth**: HTTP-only cookies for SSR pages; Bearer tokens for API access

## Models

### User

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| email | String(255) | Unique, indexed |
| hashed_password | String(255) | bcrypt hash |
| display_name | String(100) | Optional |
| is_active | Boolean | Default True |
| created_at | DateTime | Server default |
| updated_at | DateTime | On update |

### UserProfile

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users.id, unique, cascade delete |
| interests | JSONB | e.g. ["exams", "schemes"] |
| date_of_birth | Date | Optional |
| gender | String(20) | Optional |
| state | String(100) | Optional |
| district | String(100) | Optional |
| education_level | String(50) | Optional |
| category | String(30) | Optional |
| employment_status | String(30) | Optional |
| occupation | String(100) | Optional |
| annual_income | String(30) | Optional |
| business_industries | JSONB | Optional |
| business_stage | String(30) | Optional |
| business_capital | String(30) | Optional |
| has_business | Boolean | Optional |
| profile_completeness | Integer | 0-100 |
| last_match_at | DateTime | Optional |
| created_at | DateTime | Server default |
| updated_at | DateTime | On update |

## Authentication

### Registration

```
POST /api/auth/register
{
  "email": "user@example.com",
  "password": "SecurePass1",
  "confirm_password": "SecurePass1",
  "display_name": "Optional Name"
}
```

- Password requires: 8+ chars, 1 uppercase, 1 digit
- Email validated and uniqueness checked
- Creates empty UserProfile automatically
- Returns user data + sets `svatantra_session` HTTP-only cookie

### Login

```
POST /api/auth/login
{
  "email": "user@example.com",
  "password": "SecurePass1"
}
```

- Returns user data + sets `svatantra_session` cookie
- Returns 401 on invalid credentials

### Logout

```
POST /api/auth/logout
```

- Clears the session cookie

### Current User

```
GET /api/auth/me
```

- Returns current user data (requires auth)
- Returns 401 if not authenticated

## Profile Management

### Get Profile

```
GET /api/profile
```

- Returns the user's saved profile
- Returns empty defaults if no profile exists

### Update Profile

```
PUT /api/profile
{
  "interests": ["exams", "schemes"],
  "state": "Maharashtra",
  "education_level": "graduate",
  "category": "general",
  "employment_status": "employed"
}
```

- Partial updates supported (only sent fields are updated)
- `interests` is required (no default)

### Profile Completeness

```
GET /api/profile/completeness
```

- Returns completeness percentage and missing fields

### Match with Saved Profile

```
POST /api/profile/match
```

- Runs matching engine using the user's saved profile
- Returns same format as anonymous `/api/matches`

### Change Password

```
POST /api/profile/change-password
{
  "current_password": "OldPass1",
  "new_password": "NewPass2",
  "confirm_password": "NewPass2"
}
```

- Requires current password verification
- New password must meet strength requirements

### Delete Account

```
DELETE /api/profile/account
```

- Permanently deletes user and profile
- Cascades to all related data
- Frees email for re-registration

## SSR Pages

| Route | Description |
|-------|-------------|
| `/register` | Registration form (noindex) |
| `/login` | Login form (noindex) |
| `/dashboard` | User dashboard with profile summary, match stats, account settings (noindex) |
| `/profile` | Profile edit form with password change section (noindex) |

All user pages are `noindex` — they should not appear in search results.

## Saved Opportunities

Users can save/bookmark opportunities from the opportunity detail page or match results. Saved opportunities appear on the dashboard with a quick unsave button.

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/saved` | Save an opportunity |
| DELETE | `/api/saved/{opportunity_id}` | Remove from saved |
| GET | `/api/saved` | List all saved (with full opportunity data) |
| GET | `/api/saved/check/{opportunity_id}` | Check if saved |
| GET | `/api/saved/count` | Get count of saved |

### Dashboard

The dashboard shows:
- **Your Profile** — summary of saved profile fields
- **Opportunity Matches** — likely/potential/insufficient counts
- **Saved Opportunities** — list with opportunity name, category, deadline, and unsave button
- **Profile Completeness** — progress bar with missing fields
- **Account Settings** — edit profile, sign out, delete account

## Security

- **Password storage**: bcrypt (via passlib), never stored in plaintext
- **JWT tokens**: 7-day expiry, `user:` subject prefix (distinguishes from admin tokens)
- **Session cookie**: HTTP-only (`svatantra_session`), not accessible to JavaScript
- **Cross-user isolation**: Each user can only access their own profile
- **Admin isolation**: Public user tokens cannot access admin endpoints (401/403)
- **Data minimization**: Never collects Aadhaar, PAN, phone, bank info

## Testing

Run user accounts tests:

```bash
python -m pytest tests/api/test_user_accounts.py -v
```

32 tests covering:
- Registration (success, duplicate, weak password, mismatch)
- Login (success, wrong password, nonexistent user)
- Logout (clears session)
- Profile CRUD (get, update, partial update, validation, completeness)
- Matching with saved profile
- Password change (success, wrong current, mismatch)
- Account deletion (with and without profile)
- Cross-user security
- Admin isolation
- Page routes
- Session cookie
- Password never in responses

## Files

- `app/core/user_auth.py` — Auth dependencies, JWT, cookie helpers
- `app/api/v1/user_auth.py` — Auth endpoints (register, login, logout, me)
- `app/api/v1/user_profile.py` — Profile endpoints
- `app/api/v1/user_pages.py` — SSR page routes
- `app/templates/register.html` — Registration page
- `app/templates/login_user.html` — Login page
- `app/templates/dashboard.html` — Dashboard page
- `app/templates/profile_edit.html` — Profile edit page
- `app/templates/static/user.css` — User page styles
- `app/templates/static/user.js` — User page JavaScript
- `migrations/versions/004_phase9b_user_accounts.py` — Database migration
