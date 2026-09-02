# Development Guide

## Prerequisites

- Python 3.11 or higher
- PostgreSQL 15 or higher
- Git
- A code editor (VS Code recommended)

## Quick Start

### 1. Clone and Enter Project

```bash
git clone <repo-url>
cd india-opportunity-engine
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Create database (PostgreSQL must be running)
psql -U postgres -c "CREATE DATABASE india_opportunity_engine;"
```

### 4. Environment Configuration

```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 5. Run Migrations

```bash
alembic upgrade head
```

### 6. Seed Demo Data

```bash
python -m app.utils.seed_data
```

### 7. Start Backend

```bash
uvicorn app.main:app --reload --port 8000
```

### 8. Start Frontend

In a separate terminal:

```bash
cd frontend
python -m http.server 3000
# Or use VS Code Live Server extension
```

### 9. Open Browser

- Frontend (Demo Mode): http://localhost:3000/pages/find-opportunities.html
- Frontend (API Mode): http://localhost:3000/pages/find-opportunities.html?mode=api
- API Docs: http://localhost:8000/docs

### 10. API Mode vs Demo Mode

The frontend supports two modes:
- **Demo Mode** (default): Uses hardcoded demo data, no backend needed
- **API Mode**: Communicates with the real FastAPI backend

To enable API Mode:
1. Add `?mode=api` to the URL
2. Or set `localStorage.setItem('ioe_mode', 'api')` in browser console
3. Or call `setMode('api')` from the config module

### Profile Field Contract

The backend API uses snake_case for all fields. The frontend uses camelCase internally but serializes to snake_case before sending API requests.

Canonical API fields:
- `interests`, `date_of_birth`, `state`, `district`
- `education_level`, `education_stream`, `category`
- `employment_status`, `has_business`
- `business_stage`, `business_industries`, `business_capital`

See `docs/API.md` for the complete field specification.

### Running Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test files
pytest tests/api/test_contract.py  # API contract tests
pytest tests/api/test_integration.py  # Integration tests
pytest tests/unit/test_eligibility.py  # Eligibility engine tests
```/docs

## Project Conventions

### Python Code Style

- Follow PEP 8
- Use type hints
- Docstrings for public functions
- Max line length: 100 characters

### JavaScript Code Style

- ES6+ syntax
- Use `const` and `let` (no `var`)
- Template literals for string interpolation
- Async/await for promises
- Semicolons required

### Git Commits

Use conventional commits:

```
feat: add profile onboarding flow
fix: correct age eligibility boundary
docs: update API specification
refactor: extract eligibility evaluator
test: add edge case tests for rule engine
```

### File Naming

- Python: `snake_case.py`
- JavaScript: `kebab-case.js`
- CSS: `kebab-case.css`
- HTML: `kebab-case.html`

## Development Workflow

### Adding a New API Endpoint

1. Define Pydantic schema in `schemas/`
2. Add SQLAlchemy model if needed in `models/`
3. Create service function in `services/`
4. Add route handler in `api/v1/`
5. Register router in `api/__init__.py`
6. Write tests
7. Update API documentation

### Adding a New Frontend Page

1. Create HTML file in `pages/`
2. Add page-specific CSS in `css/pages.css`
3. Create page JS file in `js/pages/`
4. Add navigation links
5. Test responsive behavior

### Adding Eligibility Rules

1. Via Admin Panel (preferred)
2. Via seed script (for demo data)
3. Direct database insert (for bulk import)

## Testing

### Backend Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/unit/test_eligibility.py

# Run with verbose output
pytest -v
```

### Frontend Testing

Manual testing checklist:

- [ ] Homepage loads on mobile (360px)
- [ ] Homepage loads on tablet (768px)
- [ ] Homepage loads on desktop (1280px)
- [ ] No horizontal overflow at any width
- [ ] All tap targets >= 44px
- [ ] Onboarding flow completes
- [ ] Profile saves correctly
- [ ] Opportunities display
- [ ] Search works
- [ ] Filters work
- [ ] Detail pages load
- [ ] Admin panel accessible
- [ ] Keyboard navigation works

### Accessibility Testing

- [ ] All images have alt text
- [ ] Form inputs have labels
- [ ] Color contrast meets WCAG AA
- [ ] Keyboard can navigate all interactive elements
- [ ] Screen reader can read page content
- [ ] Reduced motion is respected

## Common Issues

### Database Connection

```
sqlalchemy.exc.OperationalError: could not connect to server
```

Solution: Ensure PostgreSQL is running and credentials in `.env` are correct.

### Port Already in Use

```
[Errno 10048] Only one usage of each socket address is permitted
```

Solution: Kill the process using the port or use a different port.

### Migration Errors

```
alembic.util.exc.CommandError: Can't locate revision identified by 'abc123'
```

Solution: Check `alembic_version` table, may need to reset migrations.

## IDE Setup

### VS Code Extensions

- Python
- Pylance
- ESLint
- Live Server
- GitLens

### VS Code Settings

```json
{
  "python.defaultInterpreterPath": "./venv/Scripts/python.exe",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "editor.formatOnSave": true
}
```

## Debugging

### Backend

```python
# Add breakpoint in Python code
import pdb; pdb.set_trace()

# Or use VS Code debugger with launch.json
```

### Frontend

Use browser DevTools:
- Console for JavaScript errors
- Network for API calls
- Elements for DOM inspection
- Lighthouse for performance
