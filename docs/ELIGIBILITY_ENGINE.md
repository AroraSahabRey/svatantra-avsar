# Eligibility Engine Specification

## Overview

A deterministic, rule-based engine that evaluates user profiles against structured eligibility rules stored in the database. Returns a result with matched conditions, failed conditions, verification requirements, and a human-readable explanation.

## Core Principles

1. **Deterministic**: Same inputs always produce same output
2. **Transparent**: Every result includes explanation
3. **No AI judgment**: Rules are evaluated programmatically, not by LLMs
4. **Auditable**: Every rule is stored, versioned, and traceable
5. **Graceful**: Handles missing data, ambiguous cases

## Data Model

### Rule Structure

Each opportunity has one or more **eligibility rules**. Each rule has one or more **conditions**.

```
Opportunity
  └── Rule Group 1 (AND/OR)
        ├── Condition: age >= 18
        ├── Condition: age <= 30
        └── Condition: education IN [graduate, postgraduate]
  └── Rule Group 2 (OR)
        ├── Condition: state == "Punjab"
        └── Condition: state == "Haryana"
```

### Condition Schema

```json
{
  "field": "age",
  "operator": "gte",
  "value": 18,
  "value_type": "number"
}
```

### Supported Fields

| Field | Profile Path | Type |
|-------|-------------|------|
| `age` | Computed from date_of_birth | number |
| `state` | profile.state | string |
| `district` | profile.district | string |
| `education_level` | profile.education_level | string |
| `education_stream` | profile.education_stream | string |
| `category` | profile.category | string |
| `employment_status` | profile.employment_status | string |
| `has_business` | profile.has_business | boolean |
| `business_industry` | profile.business_industry | string |
| `business_capital_range` | profile.business_capital_range | string |
| `interests` | profile.interests | list |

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

## Evaluation Algorithm

### Input
- User profile (structured data)
- Set of opportunity eligibility rules (from DB)

### Process

```
1. For each opportunity:
   a. Load all active rules
   b. For each rule:
      i. Load all conditions
      ii. Evaluate each condition against profile
      iii. Combine using rule logic (AND/OR)
   c. Combine rule results:
      - If ANY rule is fully matched → Overall: LIKELY_ELIGIBLE
      - If SOME rules partially matched → REQUIRES_VERIFICATION
      - If ALL rules failed → NOT_ELIGIBLE
      - If no rules exist → REQUIRES_VERIFICATION (assume needs manual check)

2. Generate explanation:
   - List matched conditions with ✓
   - List failed conditions with ✗
   - List verification-needed items with ⚠

3. Return result object
```

### Result Object

```json
{
  "opportunity_id": "uuid",
  "status": "likely_eligible",
  "match_level": "high",
  "matched_conditions": [
    {
      "field": "age",
      "condition": "Age between 18 and 30",
      "status": "matched",
      "detail": "Your age (21) satisfies the requirement"
    }
  ],
  "failed_conditions": [
    {
      "field": "education_level",
      "condition": "Engineering degree required",
      "status": "failed",
      "detail": "Your education level (B.Com) does not match the requirement"
    }
  ],
  "verification_needed": [
    {
      "field": "documents",
      "condition": "Category certificate may be required",
      "status": "verification_needed",
      "detail": "Please verify you have the required documentation"
    }
  ],
  "explanation": "You are likely eligible based on your age and education. Please verify additional documentation requirements.",
  "next_steps": [
    "Check the official notification for exact requirements",
    "Ensure all required documents are ready",
    "Apply before the deadline"
  ]
}
```

## Status Values

| Status | Color | Meaning |
|--------|-------|---------|
| `likely_eligible` | Green | All critical conditions matched |
| `requires_verification` | Amber | Some conditions matched, some need verification |
| `not_eligible` | Red | Critical conditions not met |
| `may_become_eligible` | Blue | Currently not eligible but could be in future (e.g., age) |

## Edge Cases

### Missing Profile Data
If a required profile field is missing:
- Treat as "not provided" 
- Mark as "requires_verification"
- Never assume a value

### Age Calculation
- Calculate from date_of_birth
- Use current date
- Handle leap years correctly

### State Matching
- Exact match for single state
- "All India" scope = any state
- Null state availability = open to all

### Date Comparisons
- Compare against current date for deadlines
- "upcoming" status: application not yet open
- "active" status: currently accepting applications
- "closed" status: past deadline

### Multiple Rules (OR logic)
If an opportunity has multiple rules connected by OR:
- If ANY rule passes → likely_eligible
- If some pass → requires_verification
- If none pass → not_eligible

### Multiple Rules (AND logic)
If conditions within a rule use AND:
- ALL conditions must pass
- Any failure → rule fails

## Example Evaluation

### User Profile
```
age: 21
state: Punjab
education_level: graduate
education_stream: B.Com
category: general
employment_status: student
```

### Opportunity: UPSC CSE
```
Rules:
  - age >= 21 AND age <= 32 (AND rule)
  - education_level IN [graduate, postgraduate] (single condition rule)
```

### Evaluation
```
Rule 1: age (21) >= 21 ✓ AND age (21) <= 32 ✓ → PASS
Rule 2: education_level (graduate) IN [graduate, postgraduate] ✓ → PASS

Overall: LIKELY_ELIGIBLE

Explanation:
✓ Age requirement: Your age (21) is within the required range (21-32)
✓ Education requirement: Your education level (graduate) is accepted
```

## API Integration

### Endpoint
```
POST /api/v1/eligibility/check
```

### Request
```json
{
  "profile": { ... },
  "opportunity_ids": ["uuid1", "uuid2"]
}
```

### Response
```json
{
  "results": [
    { "opportunity_id": "uuid1", "status": "likely_eligible", ... },
    { "opportunity_id": "uuid2", "status": "not_eligible", ... }
  ]
}
```

### Performance Considerations
- Batch evaluation for multiple opportunities
- Cache frequently evaluated rules
- Index eligibility_conditions on (rule_id, field)
- For MVP: evaluate on-demand, no pre-computation

## Admin Interface

Admins can:
1. Create eligibility rules for opportunities
2. Add/remove conditions
3. Set rule logic (AND/OR)
4. Test rules against sample profiles
5. View rule version history
6. Bulk-import rules from CSV
