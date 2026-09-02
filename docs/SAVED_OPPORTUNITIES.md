# Saved Opportunities

Phase 9B.2 — Save, unsave, and manage bookmarked opportunities with deadline states, pagination, and category filtering.

## Overview

Authenticated users can save any opportunity to revisit later. Saved opportunities appear on the dashboard and a dedicated `/saved` page with filtering, sorting, and pagination.

### Key Behaviors

- **Idempotent save**: Saving twice returns the existing record (200), not an error
- **Idempotent unsave**: Removing a non-saved opportunity is safe (200), not an error
- **Live reference**: Saved records reference the live opportunity — no data duplication
- **Stale data indicator**: If an opportunity was updated after being saved, "Updated" badge appears
- **Deadline states**: Uses existing `deadline_service` for status classification

## Database

### saved_opportunities

| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FK → users.id, CASCADE DELETE |
| opportunity_id | UUID | FK → opportunities.id, CASCADE DELETE |
| created_at | DATETIME | SERVER DEFAULT |
| updated_at | DATETIME | ON UPDATE |

**Constraints:**
- `UNIQUE(user_id, opportunity_id)` — prevents duplicate bookmarks
- `INDEX(user_id)` — fast lookup by user
- Cascade: deleting a user removes their saved opportunities
- Cascade: deleting an opportunity removes all saves referencing it

## API

### Save Opportunity
```
POST /api/saved/{opportunity_id}
Response: 201 Created (new save) or 200 OK (idempotent, already saved)
```

### Unsave Opportunity
```
DELETE /api/saved/{opportunity_id}
Response: 200 OK (always, even if not saved)
```

### List Saved
```
GET /api/saved?category=exams&sort=saved_desc&limit=20&offset=0
Response: 200 {
  "items": [...],
  "total": 5,
  "page": 1,
  "limit": 20
}
```

**Query Parameters:**
- `category`: Filter by category slug (`exams`, `schemes`, `business`)
- `sort`: `saved_desc` (default), `deadline`, `updated_desc`
- `limit`: Items per page (1-100, default 20)
- `offset`: Pagination offset (default 0)

Each item includes:
- `id`, `opportunity_id`, `created_at`, `updated_at`
- `opportunity`: Full opportunity object with category
- `deadline_state`: `open`, `closing_soon`, `upcoming`, `closed`, `date_unknown`
- `deadline_label`: Human-readable deadline text
- `saved_after_update`: Boolean — `true` if opportunity was updated after being saved

### Check Saved State
```
GET /api/saved/check/{opportunity_id}
Response: 200 { "saved": true/false }
```

### Saved Count
```
GET /api/saved/count
Response: 200 { "count": 3 }
```

## Pages

| Route | Description | noindex |
|-------|-------------|---------|
| `/saved` | Dedicated saved opportunities page | Yes |
| `/dashboard` | Dashboard with saved section (top 5) | Yes |

### Saved Page Features
- **Category filter**: All / Exams / Schemes / Business
- **Sort options**: Recently saved, Deadline, Recently updated
- **Pagination**: 20 items per page with Previous/Next
- **Saved cards**: Title, category badge, deadline badge, organization, verification status, saved date
- **Actions**: Open (link to detail), Remove (unsave with toast feedback)
- **Empty state**: "You haven't saved any opportunities yet." with CTA
- **Stale indicator**: "Updated" badge when opportunity changed after save

### Dashboard Features
- **Quick actions**: Find Opportunities, Saved (count), Edit Profile
- **Saved section**: Shows top 5 saved with "View all" link
- **Deadline states**: Color-coded badges (green=open, amber=closing soon, red=closed)
- **Unsave**: Remove button on each item

## Opportunity Detail Page

Authenticated users see a Save/Saved button on `/opportunities/<slug>`:
- **Unsaved**: "Save" button — clicks saves via API, changes to "Saved"
- **Saved**: "Saved" button — clicks unsaves via API, changes to "Save"
- **Anonymous**: "Save" button — shows "Create an account" message, redirects to register
- **Accessibility**: `aria-label` with opportunity name, keyboard accessible, focus visible

## Results Page

Result cards on `/find-opportunities.html` include Save buttons:
- Save button appears in card footer next to "View details"
- Authenticated users can save/unsave directly from results
- Anonymous users see "Create an account" toast
- No page reload on save/unsave

## Deadline States

Uses existing `deadline_service.classify_deadline()`:

| Status | Badge Color | Label |
|--------|-------------|-------|
| `open` | Green | "Open" |
| `closing_soon` | Amber | "Closing in X days" |
| `upcoming` | Blue | "Upcoming" |
| `closed` | Red | "Applications closed" |
| `date_unknown` | Gray | "Deadline unavailable" |

## Stale Data

If an opportunity's `updated_at` is later than the saved record's `created_at`:
- `saved_after_update: true` is returned in the API
- Dashboard and saved page show an "Updated" badge
- No notification is sent (future phase)

## Security

- All endpoints require authentication (session cookie or Bearer token)
- User identity from session only — never from request body
- Cross-user isolation: User A cannot access/modify User B's saves
- Account deletion cascades to remove all saved opportunities
- SQL injection: parameterized queries via SQLAlchemy ORM
- XSS: HTML escaped in templates

## Testing

```bash
python -m pytest tests/api/test_saved_opportunities.py -v
```

25 tests covering:
- Save/unsave (CRUD)
- Idempotent save (200 on duplicate)
- Idempotent unsave (200 on non-saved)
- Invalid UUID handling (422)
- List with pagination, filtering, sorting
- Deadline state enrichment
- Stale data detection
- Check saved state
- Count
- Cross-user isolation
- Unauthenticated access (401)
- Account deletion cascade
- Page rendering (saved page, dashboard, opportunity detail)

## Files

- `app/api/v1/saved_opportunities.py` — API endpoints
- `app/schemas/__init__.py` — SavedOpportunityResponse, SavedOpportunitiesListResponse
- `app/models/__init__.py` — SavedOpportunity model
- `app/api/v1/user_pages.py` — /saved page route
- `app/templates/saved.html` — Saved page template
- `app/templates/dashboard.html` — Dashboard with saved section
- `app/templates/opportunity.html` — Opportunity detail with save button
- `app/templates/static/user.js` — Dashboard + saved page + opportunity save JS
- `app/templates/static/user.css` — All saved/deadline/badge styles
- `frontend/js/core/api.js` — saveOpportunity, unsaveOpportunity, checkSaved
- `frontend/js/pages/results.js` — Save buttons on result cards
- `frontend/css/pages/results.css` — Save button styles for results
- `migrations/versions/005_phase9b2_saved_opportunities.py` — Migration
- `tests/api/test_saved_opportunities.py` — 25 tests
