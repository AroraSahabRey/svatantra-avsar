# स्वतंत्र AVSAR

An independent platform for people in India to discover opportunities — competitive exams, government schemes, and business opportunities — personalized to their profile.

## What It Does

Users enter their personal, educational, geographic, financial, and professional information. The platform determines which opportunities are relevant and explains why, with links to official sources.

**Core flow:**

```
Person → Eligibility/Profile → Opportunities → Recommendations → Action → Official Source
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, Vanilla JavaScript (ES6+) |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| API Style | REST |

## Project Structure

```
india-opportunity-engine/
├── frontend/          # Static HTML/CSS/JS frontend
│   ├── pages/
│   ├── components/
│   ├── css/
│   ├── js/
│   └── assets/
├── backend/           # FastAPI application
│   └── app/
│       ├── api/       # Route handlers
│       ├── core/      # Config, security
│       ├── models/    # SQLAlchemy models
│       ├── schemas/   # Pydantic schemas
│       ├── services/  # Business logic
│       └── utils/     # Helpers
├── database/          # Migrations, seeds
├── tests/             # Unit, integration, e2e
├── scripts/           # Utility scripts
├── docs/              # Documentation
└── assets/            # Shared assets
```

## Getting Started

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for local setup instructions.

## Documentation

- [Product Specification](docs/PRODUCT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Design System](docs/DESIGN.md)
- [Database Schema](docs/DATABASE.md)
- [Eligibility Engine](docs/ELIGIBILITY_ENGINE.md)
- [API Reference](docs/API.md)
- [Security](docs/SECURITY.md)
- [SEO](docs/SEO.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Data Sources](docs/DATA_SOURCES.md)
- [Roadmap](docs/ROADMAP.md)

## Important Disclaimer

This is an **information and discovery platform**. It is NOT an official government website. All eligibility results are informational and subject to official verification. Users should always verify details against the latest official notifications.
