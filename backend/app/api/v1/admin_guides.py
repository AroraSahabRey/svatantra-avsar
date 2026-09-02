"""
Admin guide management routes.
"""

import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_admin, require_permission
from app.core.database import get_db
from app.models import AdminUser
from app.models.guide import Guide
from app.services.audit_service import log_action, Actions

router = APIRouter(prefix="/admin/guides", tags=["admin-guides"])


class GuideCreate(BaseModel):
    slug: str = Field(..., min_length=1, max_length=200)
    title: str = Field(..., min_length=1, max_length=300)
    description: Optional[str] = None
    content: Optional[str] = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    category: Optional[str] = None
    state: Optional[str] = None
    education_level: Optional[str] = None
    target_audience: Optional[str] = None
    tags: Optional[list] = None
    related_opportunity_slugs: Optional[list] = None
    related_guide_slugs: Optional[list] = None
    status: str = "draft"


class GuideUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    category: Optional[str] = None
    state: Optional[str] = None
    education_level: Optional[str] = None
    target_audience: Optional[str] = None
    tags: Optional[list] = None
    related_opportunity_slugs: Optional[list] = None
    related_guide_slugs: Optional[list] = None
    status: Optional[str] = None


def guide_to_dict(g: Guide) -> dict:
    return {
        "id": str(g.id),
        "slug": g.slug,
        "title": g.title,
        "description": g.description,
        "category": g.category,
        "state": g.state,
        "education_level": g.education_level,
        "status": g.status,
        "published_at": g.published_at.isoformat() if g.published_at else None,
        "updated_at": g.updated_at.isoformat() if g.updated_at else None,
        "is_featured": g.is_featured,
    }


@router.get("")
async def list_guides(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("guides:read")),
):
    query = select(Guide)
    count_query = select(func.count(Guide.id))

    if status_filter:
        query = query.where(Guide.status == status_filter)
        count_query = count_query.where(Guide.status == status_filter)

    if search:
        search_pattern = f"%{search}%"
        from sqlalchemy import or_
        f = or_(Guide.title.ilike(search_pattern), Guide.slug.ilike(search_pattern))
        query = query.where(f)
        count_query = count_query.where(f)

    total = (await db.execute(count_query)).scalar()
    query = query.order_by(Guide.updated_at.desc()).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(query)
    guides = result.scalars().all()

    return {"items": [guide_to_dict(g) for g in guides], "total": total, "page": page, "per_page": per_page}


@router.get("/{guide_id}")
async def get_guide(
    guide_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("guides:read")),
):
    result = await db.execute(select(Guide).where(Guide.id == uuid.UUID(guide_id)))
    g = result.scalar_one_or_none()
    if not g:
        raise HTTPException(status_code=404, detail="Guide not found")
    return {
        "id": str(g.id), "slug": g.slug, "title": g.title, "description": g.description,
        "content": g.content, "seo_title": g.seo_title, "seo_description": g.seo_description,
        "category": g.category, "state": g.state, "education_level": g.education_level,
        "target_audience": g.target_audience, "tags": g.tags,
        "related_opportunity_slugs": g.related_opportunity_slugs,
        "related_guide_slugs": g.related_guide_slugs,
        "status": g.status, "published_at": g.published_at.isoformat() if g.published_at else None,
        "updated_at": g.updated_at.isoformat() if g.updated_at else None,
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_guide(
    data: GuideCreate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("guides:write")),
):
    existing = await db.execute(select(Guide).where(Guide.slug == data.slug))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Guide with this slug already exists")

    guide = Guide(
        id=uuid.uuid4(), slug=data.slug, title=data.title, description=data.description,
        content=data.content, seo_title=data.seo_title, seo_description=data.seo_description,
        category=data.category, state=data.state, education_level=data.education_level,
        target_audience=data.target_audience, tags=data.tags,
        related_opportunity_slugs=data.related_opportunity_slugs,
        related_guide_slugs=data.related_guide_slugs, status=data.status,
    )
    db.add(guide)
    await db.flush()

    await log_action(db, admin_user_id=current_user.id, admin_username=current_user.username,
        action=Actions.GUIDE_CREATED, resource_type="guide", resource_id=str(guide.id), resource_name=guide.title)

    return {"id": str(guide.id), "slug": guide.slug}


@router.put("/{guide_id}")
async def update_guide(
    guide_id: str, data: GuideUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("guides:write")),
):
    result = await db.execute(select(Guide).where(Guide.id == uuid.UUID(guide_id)))
    guide = result.scalar_one_or_none()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found")

    for field, value in data.dict(exclude_unset=True).items():
        setattr(guide, field, value)

    await db.flush()
    await log_action(db, admin_user_id=current_user.id, admin_username=current_user.username,
        action=Actions.GUIDE_UPDATED, resource_type="guide", resource_id=str(guide.id), resource_name=guide.title)

    return {"id": str(guide.id), "slug": guide.slug}


@router.post("/{guide_id}/publish")
async def publish_guide(
    guide_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("guides:publish")),
):
    result = await db.execute(select(Guide).where(Guide.id == uuid.UUID(guide_id)))
    guide = result.scalar_one_or_none()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found")

    guide.status = "published"
    guide.published_at = datetime.utcnow()
    await db.flush()

    await log_action(db, admin_user_id=current_user.id, admin_username=current_user.username,
        action=Actions.GUIDE_PUBLISHED, resource_type="guide", resource_id=str(guide.id), resource_name=guide.title)

    return {"id": str(guide.id), "status": guide.status}


@router.post("/{guide_id}/unpublish")
async def unpublish_guide(
    guide_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: AdminUser = Depends(require_permission("guides:publish")),
):
    result = await db.execute(select(Guide).where(Guide.id == uuid.UUID(guide_id)))
    guide = result.scalar_one_or_none()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found")

    guide.status = "draft"
    await db.flush()

    await log_action(db, admin_user_id=current_user.id, admin_username=current_user.username,
        action=Actions.GUIDE_UNPUBLISHED, resource_type="guide", resource_id=str(guide.id), resource_name=guide.title)

    return {"id": str(guide.id), "status": guide.status}
