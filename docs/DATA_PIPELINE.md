# Data Pipeline Architecture

## Overview

स्वतंत्र AVSAR uses a structured data pipeline to import, validate, and manage real opportunities from official government sources.

## Pipeline Stages

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Discovery   │────▶│  Extraction  │────▶│   Review     │────▶│  Publishing  │
│              │     │              │     │              │     │              │
│ - Web crawl  │     │ - Parse HTML │     │ - Human QA   │     │ - Make live  │
│ - API fetch  │     │ - Extract    │     │ - Verify     │     │ - Index      │
│ - Manual     │     │   fields     │     │ - Approve    │     │ - Notify     │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
       │                    │                    │                    │
       ▼                    ▼                    ▼                    ▼
  discovered           extracted           needs_review           published
```

## Pipeline States

| State | Description | Next States |
|-------|-------------|-------------|
| `discovered` | Raw source found | `extracted`, `rejected` |
| `extracted` | Data parsed from source | `needs_review`, `verified` |
| `needs_review` | Requires human verification | `verified`, `rejected` |
| `verified` | Human-approved | `published` |
| `published` | Live and visible to users | `expired`, `needs_review` |
| `expired` | Past deadline, needs review | `needs_review`, `published` |
| `rejected` | Not suitable for platform | (terminal state) |

## Data Import Pipeline

### 1. Validation (`import_service.py`)

Validates incoming opportunity records before import:

- **Required fields**: name, category, description
- **Official source**: At least one valid URL (http/https)
- **Date formats**: ISO 8601 (YYYY-MM-DD)
- **Eligibility rules**: Proper structure with field/operator

### 2. Duplicate Detection (`import_service.py`)

Checks for potential duplicates using:

- **Exact name match**: Normalized title comparison
- **Same organization**: Source organization similarity
- **Same official URL**: URL matching

Duplicates are flagged but not automatically rejected (for review).

### 3. Rule Generation (`import_service.py`)

Automatically generates eligibility rules from structured data:

- **Age requirements**: min_age/max_age → `gte`/`lte` operators
- **Education levels**: education_levels → `in` operator
- **State availability**: state_availability → `in` operator
- **Category requirements**: category_requirement → `in` operator

Ambiguous requirements are flagged for manual review.

### 4. Import (`import_service.py`)

Creates database records with:

- **Opportunity**: Main record with all fields
- **Official Sources**: Linked source URLs
- **Eligibility Rules**: Generated or provided rules
- **Source Snapshot**: Original source tracking
- **Version History**: Initial version record

## Search Service (`search_service.py`)

Full-text search across opportunities:

- **Fields searched**: name, description, source_organization
- **Filters**: category, state, pipeline_status, is_demo
- **Relevance ranking**: Title matches prioritized
- **Pagination**: Configurable page size

## Quality Service (`quality_service.py`)

Data quality monitoring and reporting:

### Quality Metrics

- Total opportunities by status
- Demo vs real opportunity counts
- Missing fields (description, organization, URLs)
- Opportunities needing review
- Potentially expired opportunities
- Recently updated records

### Expiration Handling

- Flag opportunities with passed deadlines
- Don't auto-delete (opportunities recur)
- Set `review_after` timestamp for follow-up
- Human reviews and decides to update or remove

## Source Registry (`source_registry`)

Tracks verified official government domains:

| Source Type | Description |
|-------------|-------------|
| `central_gov` | Central government portals |
| `state_gov` | State government portals |
| `department` | Specific departments |
| `agency` | Government agencies |
| `recruitment` | Recruitment bodies (SSC, UPSC, IBPS) |
| `scheme_portal` | Scheme-specific portals |

## Import Script Usage

### Dry Run (Validation Only)

```bash
cd backend
python -m app.utils.seed_real_data --dry-run
```

### Full Import

```bash
cd backend
python -m app.utils.seed_real_data
```

### Import Log

Each import creates a `data_import_logs` record tracking:

- Batch identifier
- Import type (json, csv, manual)
- Start/end timestamps
- Success/failure counts
- Error details

## Data Versioning

Every opportunity tracks versions:

```json
{
  "version_number": 1,
  "changed_at": "2026-08-29T10:00:00Z",
  "changed_by": "import",
  "change_reason": "Initial import from batch: real_data_20260829",
  "changed_fields": ["name", "description"],
  "snapshot": { ... }
}
```

## Source Snapshots

Tracks original source material:

```json
{
  "source_url": "https://ssc.nic.in/notice/2026",
  "source_type": "html",
  "retrieved_at": "2026-08-29T10:00:00Z",
  "content_hash": "sha256:...",
  "extraction_status": "success"
}
```

## Future Enhancements

- **Automated crawling**: Scheduled web crawlers for official sources
- **Change detection**: Monitor source pages for updates
- **ML extraction**: AI-powered field extraction from PDFs
- **Bulk import**: CSV/JSON file upload via admin API
- **Source verification**: Automated URL validity checks
