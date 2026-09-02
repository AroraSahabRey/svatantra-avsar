"""
Data import pipeline for real opportunities.

Handles:
- Import validation
- Duplicate detection
- Rule generation
- Verification state management
"""

import re
import hashlib
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    Opportunity, OpportunityCategory, EligibilityRule, EligibilityCondition,
    OfficialSource, SourceSnapshot, OpportunityVersion, SourceRegistry
)


# ── Validation ──

class ImportError(Exception):
    """Base exception for import errors."""
    pass


class ValidationError(ImportError):
    """Validation failed for a record."""
    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__(f"Validation failed: {'; '.join(errors)}")


def validate_opportunity_record(record: Dict) -> List[str]:
    """
    Validate an opportunity record before import.
    Returns list of errors (empty if valid).
    """
    errors = []

    # Required fields
    if not record.get("name") and not record.get("title"):
        errors.append("Title/name is required")

    if not record.get("category"):
        errors.append("Category is required")
    elif record["category"] not in ["exams", "schemes", "business"]:
        errors.append(f"Invalid category: {record['category']}")

    if not record.get("description"):
        errors.append("Description is required")

    # Official source validation
    sources = record.get("official_sources", [])
    if not sources and not record.get("official_website_url"):
        errors.append("At least one official source URL is required")

    for source in sources:
        url = source.get("url", "")
        if not url:
            errors.append("Source URL cannot be empty")
        elif not url.startswith(("http://", "https://")):
            errors.append(f"Invalid source URL: {url}")

    # Date validation
    for date_field in ["application_opening_date", "application_closing_date", "exam_date"]:
        val = record.get(date_field)
        if val and isinstance(val, str):
            try:
                date.fromisoformat(val)
            except ValueError:
                errors.append(f"Invalid date format for {date_field}: {val}")

    # Eligibility rules structure
    rules = record.get("eligibility_rules", [])
    for rule in rules:
        if not isinstance(rule, dict):
            errors.append("Eligibility rule must be a dictionary")
            continue
        conditions = rule.get("conditions", [])
        if not conditions:
            errors.append("Eligibility rule must have at least one condition")
        for cond in conditions:
            if not cond.get("field"):
                errors.append("Condition must have a 'field'")
            if not cond.get("operator"):
                errors.append("Condition must have an 'operator'")

    return errors


def normalize_slug(name: str) -> str:
    """Generate a URL-friendly slug from a name."""
    slug = name.lower().strip()
    slug = slug.replace("/", " ").replace("&", " and ")
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[_\s]+', '-', slug)
    slug = re.sub(r'-+', '-', slug)
    slug = slug.strip('-')
    return slug


def compute_content_hash(content: str) -> str:
    """Compute SHA-256 hash of content."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


# ── Duplicate Detection ──

async def detect_duplicates(
    db: AsyncSession,
    record: Dict,
    exclude_id: Optional[UUID] = None
) -> List[Opportunity]:
    """
    Check for potential duplicate opportunities.
    
    Matching signals:
    - Normalized title similarity
    - Same organization
    - Same official URL
    
    Returns list of potential duplicates.
    """
    name = record.get("name") or record.get("title", "")
    org = record.get("source_organization", "")
    sources = record.get("official_sources", [])
    official_urls = [s.get("url", "") for s in sources if s.get("url")]
    if record.get("official_website_url"):
        official_urls.append(record["official_website_url"])

    query = select(Opportunity).where(Opportunity.is_demo == False)

    if exclude_id:
        query = query.where(Opportunity.id != exclude_id)

    # Check by organization + similar name
    if org:
        query = query.where(Opportunity.source_organization.ilike(f"%{org}%"))

    result = await db.execute(query)
    candidates = result.scalars().all()

    duplicates = []
    for candidate in candidates:
        # Exact name match
        if candidate.name.lower().strip() == name.lower().strip():
            duplicates.append(candidate)
            continue

        # Check official URLs
        for url in official_urls:
            if url and candidate.official_website_url == url:
                duplicates.append(candidate)
                break

    return duplicates


# ── Rule Generation ──

def generate_rules_from_record(record: Dict) -> List[Dict]:
    """
    Generate eligibility rules from an opportunity record.
    
    If requirements cannot be safely structured, marks them for review.
    Returns list of rule dictionaries.
    """
    rules = []
    conditions = []

    # Age requirements
    min_age = record.get("min_age")
    max_age = record.get("max_age")
    if min_age is not None:
        conditions.append({
            "field": "age",
            "operator": "gte",
            "value": min_age,
            "value_type": "number"
        })
    if max_age is not None:
        conditions.append({
            "field": "age",
            "operator": "lte",
            "value": max_age,
            "value_type": "number"
        })

    # Education requirements
    education_levels = record.get("education_levels", [])
    if education_levels:
        conditions.append({
            "field": "education_level",
            "operator": "in",
            "value": education_levels,
            "value_type": "list"
        })

    # State requirements
    state_availability = record.get("state_availability")
    if state_availability and isinstance(state_availability, list) and len(state_availability) > 0:
        conditions.append({
            "field": "state",
            "operator": "in",
            "value": state_availability,
            "value_type": "list"
        })

    # Category requirements
    category_req = record.get("category_requirement")
    if category_req and isinstance(category_req, list) and len(category_req) > 0:
        conditions.append({
            "field": "category",
            "operator": "in",
            "value": category_req,
            "value_type": "list"
        })

    # Build rule if we have conditions
    if conditions:
        rules.append({
            "description": "Eligibility requirements",
            "logic": "AND",
            "conditions": conditions
        })

    # If there are unstructured requirements, flag for review
    if record.get("has_ambiguous_requirements"):
        rules.append({
            "description": "Requires manual review - ambiguous requirements",
            "logic": "AND",
            "conditions": [{
                "field": "needs_review",
                "operator": "eq",
                "value": True,
                "value_type": "boolean"
            }]
        })

    return rules


# ── Import Pipeline ──

async def import_opportunity(
    db: AsyncSession,
    record: Dict,
    import_batch: str,
    skip_duplicates: bool = True
) -> Tuple[Optional[Opportunity], List[str]]:
    """
    Import a single opportunity record.
    
    Returns:
        Tuple of (created opportunity or None, list of warnings)
    """
    warnings = []

    # Validate
    errors = validate_opportunity_record(record)
    if errors:
        raise ValidationError(errors)

    # Check for duplicates
    if skip_duplicates:
        duplicates = await detect_duplicates(db, record)
        if duplicates:
            warnings.append(f"Potential duplicate found: {duplicates[0].name}")
            return None, warnings

    # Get or create category
    category_slug = record["category"]
    result = await db.execute(
        select(OpportunityCategory).where(OpportunityCategory.slug == category_slug)
    )
    category = result.scalar_one_or_none()
    if not category:
        raise ValidationError([f"Category not found: {category_slug}"])

    # Generate slug
    name = record.get("name") or record.get("title")
    slug = normalize_slug(name)

    # Check slug uniqueness
    existing = await db.execute(
        select(Opportunity).where(Opportunity.slug == slug)
    )
    if existing.scalar_one_or_none():
        slug = f"{slug}-{import_batch[:8]}"
        warnings.append(f"Slug was duplicated, modified to: {slug}")

    # Create opportunity
    opportunity = Opportunity(
        category_id=category.id,
        name=name,
        slug=slug,
        description=record.get("description"),
        full_description=record.get("full_description"),
        type=record.get("type"),
        scope=record.get("scope", "national"),
        state_availability=record.get("state_availability"),
        target_beneficiaries=record.get("target_beneficiaries"),
        benefits=record.get("benefits"),
        required_documents=record.get("required_documents"),
        application_process=record.get("application_process"),
        application_url=record.get("application_url"),
        application_opening_date=_parse_date(record.get("application_opening_date")),
        application_closing_date=_parse_date(record.get("application_closing_date")),
        exam_date=_parse_date(record.get("exam_date")),
        status=record.get("status", "active"),
        source_organization=record.get("source_organization"),
        official_website_url=record.get("official_website_url"),
        official_notification_url=record.get("official_notification_url"),
        verification_status="unverified",
        pipeline_status="published",
        source_id=record.get("source_id"),
        tags=record.get("tags"),
        is_demo=False,
    )
    db.add(opportunity)
    await db.flush()

    # Create official sources
    for source_data in record.get("official_sources", []):
        source = OfficialSource(
            opportunity_id=opportunity.id,
            label=source_data.get("label", "Official Source"),
            url=source_data["url"],
            type=source_data.get("type", "website"),
            is_primary=source_data.get("is_primary", False),
        )
        db.add(source)

    # Create eligibility rules
    rules_data = generate_rules_from_record(record)
    for rule_data in rules_data:
        conditions_data = rule_data.pop("conditions", [])
        rule = EligibilityRule(
            opportunity_id=opportunity.id,
            description=rule_data.get("description"),
            logic=rule_data.get("logic", "AND"),
        )
        db.add(rule)
        await db.flush()

        for i, cond_data in enumerate(conditions_data):
            condition = EligibilityCondition(
                rule_id=rule.id,
                sort_order=i,
                **cond_data,
            )
            db.add(condition)

    # Create source snapshot
    if record.get("source_url"):
        snapshot = SourceSnapshot(
            opportunity_id=opportunity.id,
            source_url=record["source_url"],
            source_type=record.get("source_type", "manual"),
            retrieved_at=datetime.utcnow(),
            content_hash=record.get("content_hash"),
            extraction_status="success",
        )
        db.add(snapshot)

    # Create initial version
    version = OpportunityVersion(
        opportunity_id=opportunity.id,
        version_number=1,
        changed_at=datetime.utcnow(),
        changed_by="import",
        change_reason=f"Initial import from batch: {import_batch}",
        snapshot={
            "name": name,
            "category": category_slug,
            "description": record.get("description"),
        },
    )
    db.add(version)

    await db.commit()
    return opportunity, warnings


def _parse_date(value) -> Optional[date]:
    """Parse a date value from various formats."""
    if value is None:
        return None
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None
    return None


# ── Batch Import ──

async def import_batch(
    db: AsyncSession,
    records: List[Dict],
    import_type: str = "manual",
    skip_duplicates: bool = True
) -> Dict:
    """
    Import a batch of opportunity records.
    
    Returns summary of import results.
    """
    import_batch = f"batch_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    results = {
        "batch": import_batch,
        "total": len(records),
        "successful": 0,
        "failed": 0,
        "skipped": 0,
        "errors": [],
        "warnings": [],
    }

    for i, record in enumerate(records):
        try:
            opportunity, warnings = await import_opportunity(
                db, record, import_batch, skip_duplicates
            )
            if opportunity:
                results["successful"] += 1
                results["warnings"].extend(warnings)
            else:
                results["skipped"] += 1
                results["warnings"].extend(warnings)
        except ValidationError as e:
            results["failed"] += 1
            results["errors"].append({
                "record": i,
                "name": record.get("name") or record.get("title", "Unknown"),
                "errors": e.errors,
            })
        except Exception as e:
            results["failed"] += 1
            results["errors"].append({
                "record": i,
                "name": record.get("name") or record.get("title", "Unknown"),
                "errors": [str(e)],
            })

    return results
