"""
Admin opportunity management routes — CRUD, publish, review, version history.
"""

import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_admin, require_role, require_permission, ROLE_ADMIN, ROLE_EDITOR
from app.core.database import get_db
from app.models import (
    Opportunity, EligibilityRule, EligibilityCondition,
    OfficialSource, ImportantDate, Benefit, Document,
    OpportunityVersion, OpportunityReview, AuditLog, AdminUser,
)
from app.services.audit_service import log_action, Actions
from app.services.rule_validator import validate_rule_for_save, human_readable_rule
from app.utils.seo import generate_slug

router = APIRouter(prefix="/admin/opportunities", tags=["admin-opportunities"])


# ── Schemas ──

class OpportunityListResponse(BaseModel):
    items: List[dict]
    total: int
    page: int
    per_page: int

class OpportunityCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=500)
    category_id: str
    description: Optional[str] = None
    full_description: Optional[str] = None
    type: Optional[str] = None
    scope: Optional[str] = None
    state_availability: Optional[list] = None
    target_beneficiaries: Optional[str] = None
    benefits: Optional[str] = None
    application_process: Optional[str] = None
    application_url: Optional[str] = None
    application_opening_date: Optional[str] = None
    application_closing_date: Optional[str] = None
    exam_date: Optional[str] = None
    status: str = "active"
    is_featured: bool = False
    source_organization: Optional[str] = None
    official_website_url: Optional[str] = None
    official_notification_url: Optional[str] = None
    tags: Optional[list] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None

class OpportunityUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=500)
    category_id: Optional[str] = None
    description: Optional[str] = None
    full_description: Optional[str] = None
    type: Optional[str] = None
    scope: Optional[str] = None
    state_availability: Optional[list] = None
    target_beneficiaries: Optional[str] = None
    benefits: Optional[str] = None
    application_process: Optional[str] = None
    application_url: Optional[str] = None
    application_opening_date: Optional[str] = None
    application_closing_date: Optional[str] = None
    exam_date: Optional[str] = None
    status: Optional[str] = None
    is_featured: Optional[bool] = None
    source_organization: Optional[str] = None
    official_website_url: Optional[str] = None
    official_notification_url: Optional[str] = None
    tags: Optional[list] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    pipeline_status: Optional[str] = None
    verification_status: Optional[str] = None
    verification_notes: Optional[str] = None

class RuleCreate(BaseModel):
    rule_group: Optional[str] = None
    description: Optional[str] = None
    logic: str = "AND"
    conditions: list = []

class RuleUpdate(BaseModel):
    rule_group: Optional[str] = None
    description: Optional[str] = None
    logic: Optional[str] = None
    conditions: Optional[list] = None
    is_active: Optional[bool] = None

class PublishRequest(BaseModel):
    reason: Optional[str] = None

class ReviewRequest(BaseModel):
    review_status: str = Field(..., pattern="^(approved|rejected|needs_changes)$")
    notes: Optional[str] = None


# ── Helper ──

def parse_date(date_str: Optional[str]):
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str).date()
    except (ValueError, TypeError):
        return None


def opportunity_to_dict(opp: Opportunity) -> dict:
    return {
        "id": str(opp.id),
        "name": opp.name,
        "slug": opp.slug,
        "description": opp.description,
        "category_id": str(opp.category_id) if opp.category_id else None,
        "source_organization": opp.source_organization,
        "official_website_url": opp.official_website_url,
        "status": opp.status,
        "pipeline_status": opp.pipeline_status,
        "verification_status": opp.verification_status,
        "last_verified_date": opp.last_verified_date.isoformat() if opp.last_verified_date else None,
        "tags": opp.tags,
        "is_demo": opp.is_demo,
        "is_featured": opp.is_featured,
        "application_url": opp.application_url,
        "application_closing_date": opp.application_closing_date.isoformat() if opp.application_closing_date else None,
        "created_at": opp.created_at.isoformat() if opp.created_at else None,
        "updated_at": opp.updated_at.isoformat() if opp.updated_at else None,
    }


# ── List ──

@router.get("")
async def list_opportunities(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    pipeline_status: Optional[str] = None,
    verification_status: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = Query("updated_at", pattern="^(updated_at|created_at|name|verification_status)$"),
    sort_dir: str = Query("desc", pattern="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("opportunities:read")),
):
    """List opportunities with filtering, sorting, and pagination."""
    query = select(Opportunity)
    count_query = select(func.count(Opportunity.id))

    # Filters
    if category:
        from app.models import OpportunityCategory
        cat_result = await db.execute(
            select(OpportunityCategory.id).where(OpportunityCategory.slug == category)
        )
        cat_id = cat_result.scalar_one_or_none()
        if cat_id:
            query = query.where(Opportunity.category_id == cat_id)
            count_query = count_query.where(Opportunity.category_id == cat_id)

    if pipeline_status:
        query = query.where(Opportunity.pipeline_status == pipeline_status)
        count_query = count_query.where(Opportunity.pipeline_status == pipeline_status)

    if verification_status:
        query = query.where(Opportunity.verification_status == verification_status)
        count_query = count_query.where(Opportunity.verification_status == verification_status)

    if search:
        search_pattern = f"%{search}%"
        search_filter = or_(
            Opportunity.name.ilike(search_pattern),
            Opportunity.source_organization.ilike(search_pattern),
            Opportunity.slug.ilike(search_pattern),
        )
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    # Count
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Sort
    sort_col = getattr(Opportunity, sort_by)
    if sort_dir == "asc":
        query = query.order_by(sort_col.asc())
    else:
        query = query.order_by(sort_col.desc())

    # Paginate
    offset = (page - 1) * per_page
    query = query.offset(offset).limit(per_page)

    result = await db.execute(query)
    opportunities = result.scalars().all()

    return {
        "items": [opportunity_to_dict(o) for o in opportunities],
        "total": total,
        "page": page,
        "per_page": per_page,
    }


# ── Get ──

@router.get("/{opp_id}")
async def get_opportunity(
    opp_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("opportunities:read")),
):
    """Get a single opportunity with all related data."""
    result = await db.execute(
        select(Opportunity)
        .options(
            selectinload(Opportunity.eligibility_rules).selectinload(EligibilityRule.conditions),
            selectinload(Opportunity.official_sources),
            selectinload(Opportunity.important_dates),
            selectinload(Opportunity.benefits_list),
            selectinload(Opportunity.documents),
            selectinload(Opportunity.versions),
            selectinload(Opportunity.reviews),
        )
        .where(Opportunity.id == uuid.UUID(opp_id))
    )
    opp = result.scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    return {
        "id": str(opp.id),
        "name": opp.name,
        "slug": opp.slug,
        "description": opp.description,
        "full_description": opp.full_description,
        "type": opp.type,
        "scope": opp.scope,
        "state_availability": opp.state_availability,
        "target_beneficiaries": opp.target_beneficiaries,
        "benefits": opp.benefits,
        "application_process": opp.application_process,
        "application_url": opp.application_url,
        "application_opening_date": opp.application_opening_date.isoformat() if opp.application_opening_date else None,
        "application_closing_date": opp.application_closing_date.isoformat() if opp.application_closing_date else None,
        "exam_date": opp.exam_date.isoformat() if opp.exam_date else None,
        "status": opp.status,
        "is_featured": opp.is_featured,
        "source_organization": opp.source_organization,
        "official_website_url": opp.official_website_url,
        "official_notification_url": opp.official_notification_url,
        "verification_status": opp.verification_status,
        "pipeline_status": opp.pipeline_status,
        "last_verified_date": opp.last_verified_date.isoformat() if opp.last_verified_date else None,
        "verified_by": opp.verified_by,
        "verification_notes": opp.verification_notes,
        "tags": opp.tags,
        "meta_title": opp.meta_title,
        "meta_description": opp.meta_description,
        "is_demo": opp.is_demo,
        "category_id": str(opp.category_id) if opp.category_id else None,
        "created_at": opp.created_at.isoformat() if opp.created_at else None,
        "updated_at": opp.updated_at.isoformat() if opp.updated_at else None,
        "eligibility_rules": [
            {
                "id": str(r.id),
                "rule_group": r.rule_group,
                "description": r.description,
                "logic": r.logic,
                "is_active": r.is_active,
                "human_readable": human_readable_rule({"logic": r.logic, "conditions": [
                    {"field": c.field, "operator": c.operator, "value": c.value, "value_type": c.value_type}
                    for c in r.conditions
                ]}),
                "conditions": [
                    {
                        "id": str(c.id),
                        "field": c.field,
                        "operator": c.operator,
                        "value": c.value,
                        "value_type": c.value_type,
                        "sort_order": c.sort_order,
                    }
                    for c in r.conditions
                ],
            }
            for r in opp.eligibility_rules
        ],
        "official_sources": [
            {"id": str(s.id), "label": s.label, "url": s.url, "type": s.type, "is_primary": s.is_primary}
            for s in opp.official_sources
        ],
        "important_dates": [
            {"id": str(d.id), "label": d.label, "date": d.date.isoformat(), "date_end": d.date_end.isoformat() if d.date_end else None, "is_tentative": d.is_tentative}
            for d in opp.important_dates
        ],
        "benefits_list": [
            {"id": str(b.id), "title": b.title, "description": b.description, "amount": b.amount}
            for b in opp.benefits_list
        ],
        "documents": [
            {"id": str(d.id), "name": d.name, "description": d.description, "is_mandatory": d.is_mandatory}
            for d in opp.documents
        ],
        "versions": [
            {"id": str(v.id), "version_number": v.version_number, "changed_at": v.changed_at.isoformat(), "changed_by": v.changed_by, "changed_fields": v.changed_fields, "change_reason": v.change_reason}
            for v in sorted(opp.versions, key=lambda x: x.version_number, reverse=True)[:20]
        ],
        "reviews": [
            {"id": str(r.id), "review_status": r.review_status, "reviewer_notes": r.reviewer_notes, "reviewed_by": r.reviewed_by, "reviewed_at": r.reviewed_at.isoformat() if r.reviewed_at else None}
            for r in sorted(opp.reviews, key=lambda x: x.created_at, reverse=True)[:10]
        ],
    }


# ── Create ──

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_opportunity(
    data: OpportunityCreate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("opportunities:write")),
):
    """Create a new opportunity. EDITOR or ADMIN."""
    slug = generate_slug(data.name)

    # Check slug uniqueness
    existing = await db.execute(select(Opportunity).where(Opportunity.slug == slug))
    if existing.scalar_one_or_none():
        slug = f"{slug}-{str(uuid.uuid4())[:8]}"

    opp = Opportunity(
        id=uuid.uuid4(),
        name=data.name,
        slug=slug,
        description=data.description,
        full_description=data.full_description,
        type=data.type,
        scope=data.scope,
        state_availability=data.state_availability,
        target_beneficiaries=data.target_beneficiaries,
        benefits=data.benefits,
        application_process=data.application_process,
        application_url=data.application_url,
        application_opening_date=parse_date(data.application_opening_date),
        application_closing_date=parse_date(data.application_closing_date),
        exam_date=parse_date(data.exam_date),
        status=data.status,
        is_featured=data.is_featured,
        source_organization=data.source_organization,
        official_website_url=data.official_website_url,
        official_notification_url=data.official_notification_url,
        tags=data.tags,
        meta_title=data.meta_title,
        meta_description=data.meta_description,
        category_id=uuid.UUID(data.category_id),
        pipeline_status="draft",
        verification_status="unverified",
    )
    db.add(opp)
    await db.flush()

    # Create initial version
    version = OpportunityVersion(
        id=uuid.uuid4(),
        opportunity_id=opp.id,
        version_number=1,
        changed_by=current_user.username,
        changed_fields=["all"],
        change_reason="Initial creation",
        snapshot={"name": opp.name, "slug": opp.slug},
    )
    db.add(version)
    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.OPPORTUNITY_CREATED,
        resource_type="opportunity",
        resource_id=str(opp.id),
        resource_name=opp.name,
    )

    return {"id": str(opp.id), "slug": opp.slug, "name": opp.name}


# ── Update ──

@router.put("/{opp_id}")
async def update_opportunity(
    opp_id: str,
    data: OpportunityUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("opportunities:write")),
):
    """Update an opportunity. EDITOR or ADMIN."""
    result = await db.execute(select(Opportunity).where(Opportunity.id == uuid.UUID(opp_id)))
    opp = result.scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    changed_fields = []
    update_data = data.dict(exclude_unset=True)

    for field, value in update_data.items():
        old_val = getattr(opp, field, None)
        if field in ("application_opening_date", "application_closing_date", "exam_date"):
            value = parse_date(value)
        if field == "category_id" and value:
            value = uuid.UUID(value)
        if old_val != value:
            changed_fields.append(field)
            setattr(opp, field, value)

    if changed_fields:
        opp.data_version = (opp.data_version or 1) + 1

        # Create version record
        version_num = opp.data_version
        version = OpportunityVersion(
            id=uuid.uuid4(),
            opportunity_id=opp.id,
            version_number=version_num,
            changed_by=current_user.username,
            changed_fields=changed_fields,
            snapshot={f: str(getattr(opp, f, None)) for f in changed_fields},
        )
        db.add(version)
        await db.flush()

        await log_action(
            db,
            admin_user_id=current_user.id,
            admin_username=current_user.username,
            action=Actions.OPPORTUNITY_UPDATED,
            resource_type="opportunity",
            resource_id=str(opp.id),
            resource_name=opp.name,
            details={"changed_fields": changed_fields},
        )

    return {"id": str(opp.id), "slug": opp.slug, "changed_fields": changed_fields}


# ── Publish / Unpublish ──

@router.post("/{opp_id}/publish")
async def publish_opportunity(
    opp_id: str,
    data: PublishRequest = PublishRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("opportunities:publish")),
):
    """Publish an opportunity. Requires EDITOR+ role."""
    result = await db.execute(select(Opportunity).where(Opportunity.id == uuid.UUID(opp_id)))
    opp = result.scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    # Validation before publish
    errors = []
    if not opp.name:
        errors.append("Name is required")
    if not opp.source_organization:
        errors.append("Source organization is required")
    if not opp.official_website_url:
        errors.append("Official website URL is required")
    if opp.pipeline_status == "rejected":
        errors.append("Cannot publish a rejected opportunity")

    if errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Cannot publish: {'; '.join(errors)}",
        )

    opp.pipeline_status = "published"
    opp.status = "active"

    # Version
    opp.data_version = (opp.data_version or 1) + 1
    version = OpportunityVersion(
        id=uuid.uuid4(),
        opportunity_id=opp.id,
        version_number=opp.data_version,
        changed_by=current_user.username,
        changed_fields=["pipeline_status", "status"],
        change_reason=data.reason or "Published",
        snapshot={"pipeline_status": "published"},
    )
    db.add(version)
    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.OPPORTUNITY_PUBLISHED,
        resource_type="opportunity",
        resource_id=str(opp.id),
        resource_name=opp.name,
        details={"reason": data.reason},
    )

    return {"id": str(opp.id), "pipeline_status": opp.pipeline_status}


@router.post("/{opp_id}/unpublish")
async def unpublish_opportunity(
    opp_id: str,
    data: PublishRequest = PublishRequest(),
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("opportunities:publish")),
):
    """Unpublish an opportunity."""
    result = await db.execute(select(Opportunity).where(Opportunity.id == uuid.UUID(opp_id)))
    opp = result.scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    opp.pipeline_status = "draft"

    opp.data_version = (opp.data_version or 1) + 1
    version = OpportunityVersion(
        id=uuid.uuid4(),
        opportunity_id=opp.id,
        version_number=opp.data_version,
        changed_by=current_user.username,
        changed_fields=["pipeline_status"],
        change_reason=data.reason or "Unpublished",
        snapshot={"pipeline_status": "draft"},
    )
    db.add(version)
    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.OPPORTUNITY_UNPUBLISHED,
        resource_type="opportunity",
        resource_id=str(opp.id),
        resource_name=opp.name,
    )

    return {"id": str(opp.id), "pipeline_status": opp.pipeline_status}


@router.post("/{opp_id}/archive")
async def archive_opportunity(
    opp_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_role("admin")),
):
    """Archive an opportunity. ADMIN only."""
    result = await db.execute(select(Opportunity).where(Opportunity.id == uuid.UUID(opp_id)))
    opp = result.scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    opp.pipeline_status = "archived"
    opp.status = "closed"

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.OPPORTUNITY_ARCHIVED,
        resource_type="opportunity",
        resource_id=str(opp.id),
        resource_name=opp.name,
    )

    return {"id": str(opp.id), "pipeline_status": opp.pipeline_status}


# ── Review ──

@router.post("/{opp_id}/review")
async def submit_review(
    opp_id: str,
    data: ReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("reviews:write")),
):
    """Submit a review for an opportunity."""
    result = await db.execute(select(Opportunity).where(Opportunity.id == uuid.UUID(opp_id)))
    opp = result.scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    review = OpportunityReview(
        id=uuid.uuid4(),
        opportunity_id=opp.id,
        review_status=data.review_status,
        reviewer_notes=data.notes,
        reviewed_by=current_user.username,
        reviewed_at=datetime.utcnow(),
    )
    db.add(review)

    # Update opportunity verification status
    if data.review_status == "approved":
        opp.verification_status = "verified"
        opp.last_verified_date = datetime.utcnow().date()
        opp.verified_by = current_user.username
        opp.verification_notes = data.notes
    elif data.review_status == "rejected":
        opp.verification_status = "rejected"
        opp.verification_notes = data.notes

    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.REVIEW_SUBMITTED,
        resource_type="opportunity",
        resource_id=str(opp.id),
        resource_name=opp.name,
        details={"review_status": data.review_status},
    )

    return {"review_id": str(review.id), "review_status": data.review_status}


# ── Eligibility Rules ──

@router.post("/{opp_id}/rules")
async def create_rule(
    opp_id: str,
    data: RuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("rules:write")),
):
    """Create an eligibility rule for an opportunity."""
    result = await db.execute(select(Opportunity).where(Opportunity.id == uuid.UUID(opp_id)))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Opportunity not found")

    # Validate rule
    is_valid, errors = validate_rule_for_save({"logic": data.logic, "conditions": data.conditions})
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Rule validation failed: {'; '.join(errors)}",
        )

    rule = EligibilityRule(
        id=uuid.uuid4(),
        opportunity_id=uuid.UUID(opp_id),
        rule_group=data.rule_group,
        description=data.description,
        logic=data.logic,
        is_active=True,
    )
    db.add(rule)
    await db.flush()

    for i, cond_data in enumerate(data.conditions):
        cond = EligibilityCondition(
            id=uuid.uuid4(),
            rule_id=rule.id,
            field=cond_data["field"],
            operator=cond_data["operator"],
            value=cond_data.get("value"),
            value_type=cond_data.get("value_type"),
            sort_order=i,
        )
        db.add(cond)

    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.RULE_CREATED,
        resource_type="eligibility_rule",
        resource_id=str(rule.id),
        resource_name=f"Rule for {opp_id}",
    )

    return {"id": str(rule.id), "logic": rule.logic, "conditions_count": len(data.conditions)}


@router.put("/rules/{rule_id}")
async def update_rule(
    rule_id: str,
    data: RuleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("rules:write")),
):
    """Update an eligibility rule."""
    result = await db.execute(select(EligibilityRule).where(EligibilityRule.id == uuid.UUID(rule_id)))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    if data.conditions is not None:
        is_valid, errors = validate_rule_for_save({"logic": data.logic or rule.logic, "conditions": data.conditions})
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Rule validation failed: {'; '.join(errors)}",
            )

        # Delete old conditions
        old_conditions = await db.execute(
            select(EligibilityCondition).where(EligibilityCondition.rule_id == rule.id)
        )
        for old in old_conditions.scalars().all():
            await db.delete(old)

        # Add new conditions
        for i, cond_data in enumerate(data.conditions):
            cond = EligibilityCondition(
                id=uuid.uuid4(),
                rule_id=rule.id,
                field=cond_data["field"],
                operator=cond_data["operator"],
                value=cond_data.get("value"),
                value_type=cond_data.get("value_type"),
                sort_order=i,
            )
            db.add(cond)

    if data.rule_group is not None:
        rule.rule_group = data.rule_group
    if data.description is not None:
        rule.description = data.description
    if data.logic is not None:
        rule.logic = data.logic
    if data.is_active is not None:
        rule.is_active = data.is_active

    await db.flush()

    await log_action(
        db,
        admin_user_id=current_user.id,
        admin_username=current_user.username,
        action=Actions.RULE_UPDATED,
        resource_type="eligibility_rule",
        resource_id=str(rule.id),
        resource_name=f"Rule for {rule.opportunity_id}",
    )

    return {"id": str(rule.id), "logic": rule.logic}


# ── Version History ──

@router.get("/{opp_id}/versions")
async def get_versions(
    opp_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("opportunities:read")),
):
    """Get version history for an opportunity."""
    result = await db.execute(
        select(OpportunityVersion)
        .where(OpportunityVersion.opportunity_id == uuid.UUID(opp_id))
        .order_by(OpportunityVersion.version_number.desc())
        .limit(50)
    )
    versions = result.scalars().all()
    return [
        {
            "id": str(v.id),
            "version_number": v.version_number,
            "changed_at": v.changed_at.isoformat(),
            "changed_by": v.changed_by,
            "changed_fields": v.changed_fields,
            "change_reason": v.change_reason,
        }
        for v in versions
    ]


# ── Dashboard Stats ──

@router.get("/admin/dashboard-stats")
async def dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("dashboard:read")),
):
    """Get dashboard statistics."""
    from datetime import date, timedelta

    today = date.today()

    # Count by pipeline status
    status_counts = {}
    for ps in ["discovered", "extracted", "needs_review", "verified", "published", "archived", "rejected"]:
        result = await db.execute(
            select(func.count(Opportunity.id)).where(Opportunity.pipeline_status == ps)
        )
        status_counts[ps] = result.scalar()

    # Count by verification
    verify_counts = {}
    for vs in ["unverified", "verified", "rejected"]:
        result = await db.execute(
            select(func.count(Opportunity.id)).where(Opportunity.verification_status == vs)
        )
        verify_counts[vs] = result.scalar()

    # Closing soon (within 7 days)
    week_from_now = today + timedelta(days=7)
    result = await db.execute(
        select(func.count(Opportunity.id)).where(
            Opportunity.application_closing_date != None,
            Opportunity.application_closing_date <= week_from_now,
            Opportunity.application_closing_date >= today,
        )
    )
    closing_soon = result.scalar()

    # Expired
    result = await db.execute(
        select(func.count(Opportunity.id)).where(
            Opportunity.application_closing_date != None,
            Opportunity.application_closing_date < today,
        )
    )
    expired = result.scalar()

    # Total
    result = await db.execute(select(func.count(Opportunity.id)))
    total = result.scalar()

    # Guides
    from app.models.guide import Guide
    result = await db.execute(select(func.count(Guide.id)))
    total_guides = result.scalar()

    # Recently updated
    result = await db.execute(
        select(Opportunity).order_by(Opportunity.updated_at.desc()).limit(5)
    )
    recent = [opportunity_to_dict(o) for o in result.scalars().all()]

    # Needs review
    result = await db.execute(
        select(Opportunity)
        .where(Opportunity.pipeline_status == "needs_review")
        .order_by(Opportunity.updated_at.desc())
        .limit(10)
    )
    needs_review = [opportunity_to_dict(o) for o in result.scalars().all()]

    return {
        "total": total,
        "by_status": status_counts,
        "by_verification": verify_counts,
        "closing_soon": closing_soon,
        "expired": expired,
        "total_guides": total_guides,
        "recently_updated": recent,
        "needs_review": needs_review,
    }


# ── Audit Log ──

@router.get("/audit")
async def list_audit_logs(
    admin: AdminUser = Depends(require_role(ROLE_ADMIN)),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """List audit log entries."""
    result = await db.execute(
        select(AuditLog).order_by(AuditLog.created_at.desc()).offset(offset).limit(limit)
    )
    logs = result.scalars().all()

    count_result = await db.execute(select(func.count(AuditLog.id)))
    total = count_result.scalar()

    return {
        "items": [
            {
                "id": str(log.id),
                "action": log.action,
                "entity_type": log.entity_type,
                "entity_id": str(log.entity_id) if log.entity_id else None,
                "admin_user_id": str(log.admin_user_id) if log.admin_user_id else None,
                "details": log.details,
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log in logs
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }
