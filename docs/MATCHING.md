# Matching Architecture

## Overview

स्वतंत्र AVSAR uses a two-phase approach to match users with opportunities:

1. **Eligibility Evaluation** — Deterministic, rule-based assessment
2. **Relevance Ranking** — Signal-based ordering within eligibility groups

These are **strictly separated**. Ranking never overrides eligibility.

## Eligibility Engine

### Design Principles

- **Deterministic**: Same input always produces same output
- **Explainable**: Every result includes human-readable reasons
- **Testable**: Pure function, no side effects
- **No AI**: Never calls an LLM or external service

### Input

```python
profile = {
    "date_of_birth": "2000-01-15",
    "state": "Punjab",
    "education_level": "graduate",
    "category": "general",
    "interests": ["exams"],
    # ... other fields
}

rules = [
    {
        "id": "rule_id",
        "description": "Age and education requirements",
        "logic": "AND",  # or "OR"
        "conditions": [
            {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
            {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"},
        ],
    }
]
```

### Output

```python
EligibilityResult(
    status="likely_match",  # See statuses below
    matched=True,
    confidence="high",
    reasons=[...],           # Passed conditions
    failed_requirements=[...],  # Failed conditions
    unknown_requirements=[...],  # Missing information
    explanation="Based on the information you provided, you may be eligible...",
)
```

### Eligibility Statuses

| Status | Meaning | When |
|--------|---------|------|
| `likely_match` | All known requirements pass | All conditions pass, no unknowns |
| `potential_match` | Some pass, some unknown | Some conditions pass, non-critical unknowns |
| `insufficient_information` | Critical info missing | Key conditions have unknown values |
| `not_matched` | Explicit failure | Known requirement fails |

### Critical Distinction: NOT_MATCHED vs INSUFFICIENT_INFORMATION

**NOT_MATCHED** means:
- We have the information
- The information explicitly fails a requirement
- Example: User is 40, requirement is max 32

**INSUFFICIENT_INFORMATION** means:
- We don't have the information needed
- We cannot determine eligibility
- The user **may still be eligible**
- Example: User didn't provide age, requirement is 18-32

**Never** call something NOT_MATCHED when the real issue is missing information.

### Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `eq` | Equals | `"general"` eq `"general"` |
| `neq` | Not equals | `"general"` neq `"sc"` |
| `gt` | Greater than | `25` gt `18` |
| `gte` | Greater than or equal | `25` gte `18` |
| `lt` | Less than | `25` lt `32` |
| `lte` | Less than or equal | `25` lte `32` |
| `in` | Value in list | `"graduate"` in `["graduate", "postgraduate"]` |
| `nin` | Value not in list | `"general"` nin `["sc", "st"]` |
| `contains` | String contains | `"food"` contains in business_industries |
| `before` | Date before | `2026-01-01` before `2026-12-31` |
| `after` | Date after | `2026-06-01` after `2026-01-01` |
| `between` | Value in range | `25` between `[18, 32]` |

## Relevance Ranking

### Design Principles

- **Separate from eligibility**: Ranking never changes eligibility status
- **Transparent**: Every ranking signal is documented
- **No meaningless scores**: We show reasons, not percentages

### Ranking Signals

| Signal | Weight | Description |
|--------|--------|-------------|
| `category_interest` | 3.0 | User selected this category |
| `state_match` | 2.5 | User's state is available |
| `education_match` | 2.0 | Education level matches |
| `age_match` | 1.5 | Age falls in range |
| `business_industry` | 2.0 | Business industry matches |
| `business_stage` | 1.5 | Business stage matches |
| `deadline_proximity` | 1.0 | Closing soon = higher priority |
| `freshness` | 0.5 | Recently added/updated |
| `tag_match` | 1.0 | Tags match interests |

### Score Calculation

```python
score = (Σ(signal_score × weight)) / total_weight
```

Score is 0-1, used only for internal ranking within eligibility groups.

### Ranking Override Protection

```python
if eligibility_status == "not_matched":
    score = 0.0  # Hard zero
elif eligibility_status == "insufficient_information":
    score = score * 0.8  # Penalty
elif eligibility_status == "potential_match":
    score = score * 0.9  # Small penalty
```

An opportunity that fails eligibility cannot become a top result via ranking.

## Result Grouping

Results are grouped by eligibility status:

1. **LIKELY MATCHES** — All known requirements pass
2. **POTENTIAL MATCHES** — Some requirements unknown
3. **NEEDS MORE INFORMATION** — Critical info missing

NOT_MATCHED results are hidden by default.

## Profile Completeness

### Interest-Based Completeness

Only counts fields relevant to selected interests:

- **Exams**: age, state, education, category
- **Schemes**: state, category, education, employment
- **Business**: has_business, business_stage, industries, capital, state

A user interested only in exams should not need business fields for 100%.

### Completeness Output

```python
{
    "percentage": 75.0,
    "filled_fields": ["interests", "date_of_birth", "state", "education_level"],
    "missing_fields": [
        {"field": "category", "display": "Category (SC/ST/OBC etc.)", "weight": 2.0}
    ],
    "category_breakdown": {
        "exams": 80.0,
        "schemes": 60.0
    }
}
```

## Smart Follow-Ups

The system identifies missing high-value fields by analyzing:

1. Opportunities with `insufficient_information` status
2. Opportunities with `potential_match` status
3. Which missing fields would unlock the most opportunities

### Example

```python
{
    "suggestions": [
        {
            "field": "date_of_birth",
            "label": "Date of birth",
            "impact": 5,
            "opportunity_count": 5,
            "message": "Adding date of birth could help check 5 more opportunities."
        }
    ],
    "message": "Add date of birth to discover more opportunities.",
    "unlock_count": 5
}
```

## Deadline Classification

### Statuses

| Status | Condition |
|--------|-----------|
| `open` | Applications being accepted |
| `upcoming` | Applications not yet open |
| `closing_soon` | Closing within 7 days |
| `closed` | Past deadline |
| `date_unknown` | No date information |

### Timezone

All dates use Indian Standard Time (IST, UTC+5:30) for consistency with government deadlines.

## Category-Specific Matching

### Exams

Key fields: `age`, `education_level`, `state`, `category`

### Schemes

Key fields: `state`, `category`, `education_level`, `employment_status`, `has_business`

### Business

Key fields: `has_business`, `business_stage`, `business_industries`, `business_capital`, `state`

## Explanation System

Every match includes human-readable explanations:

### Likely Match

```
✓ Your age (25) meets the minimum requirement.
✓ Your education level meets the requirement.
✓ Available in Punjab.
```

### Potential Match

```
✓ Education matches
? Income information required
```

### Not Matched

```
✕ This opportunity has a maximum age limit.
```

### Insufficient Information

```
? Your date of birth was not provided.
? Your state was not provided.
```

## API Response Structure

```json
{
    "profile_summary": {
        "interests": ["exams"],
        "state": "Punjab",
        "education_level": "graduate"
    },
    "results": [
        {
            "opportunity": { ... },
            "eligibility": {
                "status": "likely_match",
                "matched": true,
                "confidence": "high",
                "reasons": [...],
                "explanation": "..."
            },
            "relevance": {
                "score": 0.85,
                "reasons": [
                    {"type": "category_interest", "text": "Matches your interest in Competitive Exams"},
                    {"type": "state_match", "text": "Available in Punjab"}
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
        "total": 10
    },
    "profile_completeness": {
        "percentage": 75.0,
        "missing_fields": [...]
    },
    "follow_ups": {
        "suggestions": [...],
        "message": "Add date of birth to discover more opportunities."
    }
}
```
