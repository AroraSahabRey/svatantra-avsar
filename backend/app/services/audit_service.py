"""
Audit logging service — records admin actions for version history and compliance.
"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditLog


async def log_action(
    db: AsyncSession,
    *,
    admin_user_id: Optional[uuid.UUID],
    admin_username: str,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    resource_name: Optional[str] = None,
    details: Optional[dict] = None,
    result: str = "success",
) -> AuditLog:
    """Record an audit log entry."""
    entry = AuditLog(
        id=uuid.uuid4(),
        timestamp=datetime.utcnow(),
        admin_user_id=admin_user_id,
        admin_username=admin_username,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else None,
        resource_name=resource_name,
        details=details,
        result=result,
    )
    db.add(entry)
    await db.flush()
    return entry


# ── Action Constants ──

class Actions:
    # Opportunities
    OPPORTUNITY_CREATED = "opportunity_created"
    OPPORTUNITY_UPDATED = "opportunity_updated"
    OPPORTUNITY_PUBLISHED = "opportunity_published"
    OPPORTUNITY_UNPUBLISHED = "opportunity_unpublished"
    OPPORTUNITY_ARCHIVED = "opportunity_archived"
    OPPORTUNITY_DELETED = "opportunity_deleted"

    # Rules
    RULE_CREATED = "rule_created"
    RULE_UPDATED = "rule_updated"
    RULE_DELETED = "rule_deleted"

    # Verification
    OPPORTUNITY_VERIFIED = "opportunity_verified"
    OPPORTUNITY_REJECTED = "opportunity_rejected"
    REVIEW_SUBMITTED = "review_submitted"

    # Guides
    GUIDE_CREATED = "guide_created"
    GUIDE_UPDATED = "guide_updated"
    GUIDE_PUBLISHED = "guide_published"
    GUIDE_UNPUBLISHED = "guide_unpublished"

    # Auth
    ADMIN_LOGIN = "admin_login"
    ADMIN_LOGOUT = "admin_logout"
    ADMIN_CREATED = "admin_created"
    ADMIN_UPDATED = "admin_updated"
