"""
Content model for SEO informational pages (guides).

These are curated content pages that provide genuine value to users
and attract organic search traffic.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Boolean, Integer, DateTime, JSON
)
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Guide(Base):
    """Informational guide page for SEO."""
    __tablename__ = "guides"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug = Column(String(255), unique=True, nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=False)

    # SEO fields
    seo_title = Column(String(200), nullable=True)
    seo_description = Column(String(300), nullable=True)

    # Categorization
    category = Column(String(100), nullable=True)  # exams, schemes, business
    state = Column(String(100), nullable=True)  # Punjab, Maharashtra, etc.
    education_level = Column(String(100), nullable=True)  # graduate, 12th, etc.
    target_audience = Column(String(200), nullable=True)
    tags = Column(JSON, nullable=True)  # Array of tags

    # Related content
    related_opportunity_slugs = Column(JSON, nullable=True)  # Array of slugs
    related_guide_slugs = Column(JSON, nullable=True)  # Array of slugs

    # Status and scheduling
    status = Column(String(50), default="draft")  # draft, published, archived
    published_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Display settings
    is_featured = Column(Boolean, default=False)
    sort_order = Column(Integer, default=0)

    # Indexation control
    noindex = Column(Boolean, default=False)
