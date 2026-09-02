"""
SQLAlchemy models for the स्वतंत्र AVSAR platform.
"""

import uuid
from datetime import datetime, date
from sqlalchemy import (
    Column, String, Text, Boolean, Integer, Date, DateTime,
    ForeignKey, Numeric, UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.core.database import Base


class TimestampMixin:
    """Mixin that adds created_at and updated_at columns."""
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class OpportunityCategory(Base, TimestampMixin):
    """Category of opportunities (exams, schemes, business)."""
    __tablename__ = "opportunity_categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    icon = Column(String(100), nullable=True)
    color = Column(String(7), nullable=True)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)

    opportunities = relationship("Opportunity", back_populates="category")


class Opportunity(Base, TimestampMixin):
    """An opportunity (exam, scheme, or business)."""
    __tablename__ = "opportunities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(UUID(as_uuid=True), ForeignKey("opportunity_categories.id"), nullable=False)
    name = Column(String(500), nullable=False)
    slug = Column(String(500), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    full_description = Column(Text, nullable=True)
    type = Column(String(100), nullable=True)
    scope = Column(String(50), nullable=True)  # national, state, regional
    state_availability = Column(JSONB, nullable=True)  # Array of states, null = all
    target_beneficiaries = Column(Text, nullable=True)
    benefits = Column(Text, nullable=True)
    required_documents = Column(JSONB, nullable=True)
    application_process = Column(Text, nullable=True)
    application_url = Column(String(500), nullable=True)
    application_opening_date = Column(Date, nullable=True)
    application_closing_date = Column(Date, nullable=True)
    exam_date = Column(Date, nullable=True)
    status = Column(String(50), default="active")  # active, closed, upcoming, draft
    is_featured = Column(Boolean, default=False)
    source_organization = Column(String(255), nullable=True)
    official_website_url = Column(String(500), nullable=True)
    official_notification_url = Column(String(500), nullable=True)

    # Verification and pipeline status
    verification_status = Column(String(50), default="unverified")
    # Pipeline states: discovered, extracted, needs_review, verified, published, expired, rejected
    pipeline_status = Column(String(50), default="discovered")
    last_verified_date = Column(Date, nullable=True)
    verified_by = Column(String(255), nullable=True)
    verification_notes = Column(Text, nullable=True)
    last_checked_at = Column(DateTime, nullable=True)

    # Source tracking
    source_id = Column(String(255), nullable=True)  # External source identifier
    data_version = Column(Integer, default=1)

    # Expiration
    expires_at = Column(DateTime, nullable=True)
    review_after = Column(DateTime, nullable=True)  # When to flag for review

    meta_title = Column(String(255), nullable=True)
    meta_description = Column(String(500), nullable=True)
    tags = Column(JSONB, nullable=True)
    is_demo = Column(Boolean, default=False)

    category = relationship("OpportunityCategory", back_populates="opportunities")
    eligibility_rules = relationship("EligibilityRule", back_populates="opportunity", cascade="all, delete-orphan")
    official_sources = relationship("OfficialSource", back_populates="opportunity", cascade="all, delete-orphan")
    important_dates = relationship("ImportantDate", back_populates="opportunity", cascade="all, delete-orphan")
    benefits_list = relationship("Benefit", back_populates="opportunity", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="opportunity", cascade="all, delete-orphan")
    source_snapshots = relationship("SourceSnapshot", back_populates="opportunity", cascade="all, delete-orphan")
    versions = relationship("OpportunityVersion", back_populates="opportunity", cascade="all, delete-orphan")
    reviews = relationship("OpportunityReview", back_populates="opportunity", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_opportunities_state_availability", "state_availability", postgresql_using="gin"),
        Index("ix_opportunities_tags", "tags", postgresql_using="gin"),
        Index("ix_opportunities_pipeline_status", "pipeline_status"),
        Index("ix_opportunities_verification_status", "verification_status"),
        Index("ix_opportunities_is_demo", "is_demo"),
    )


class EligibilityRule(Base, TimestampMixin):
    """An eligibility rule for an opportunity."""
    __tablename__ = "eligibility_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    rule_group = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    logic = Column(String(10), default="AND")  # AND, OR
    is_active = Column(Boolean, default=True)

    opportunity = relationship("Opportunity", back_populates="eligibility_rules")
    conditions = relationship("EligibilityCondition", back_populates="rule", cascade="all, delete-orphan")


class EligibilityCondition(Base):
    """A condition within an eligibility rule."""
    __tablename__ = "eligibility_conditions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("eligibility_rules.id", ondelete="CASCADE"), nullable=False)
    field = Column(String(100), nullable=False)
    operator = Column(String(50), nullable=False)
    value = Column(JSONB, nullable=True)
    value_type = Column(String(50), nullable=True)  # string, number, date, boolean, list
    group_name = Column(String(100), nullable=True)
    sort_order = Column(Integer, default=0)

    rule = relationship("EligibilityRule", back_populates="conditions")

    __table_args__ = (
        Index("ix_eligibility_conditions_rule_field", "rule_id", "field"),
    )


class OfficialSource(Base):
    """An official source URL for an opportunity."""
    __tablename__ = "official_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    label = Column(String(255), nullable=False)
    url = Column(String(500), nullable=False)
    type = Column(String(50), nullable=True)  # website, application, notification, guidelines
    is_primary = Column(Boolean, default=False)

    opportunity = relationship("Opportunity", back_populates="official_sources")


class ImportantDate(Base):
    """An important date for an opportunity."""
    __tablename__ = "important_dates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    label = Column(String(255), nullable=False)
    date = Column(Date, nullable=False)
    date_end = Column(Date, nullable=True)
    is_tentative = Column(Boolean, default=False)

    opportunity = relationship("Opportunity", back_populates="important_dates")


class Benefit(Base):
    """A benefit of an opportunity."""
    __tablename__ = "benefits"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    amount = Column(String(100), nullable=True)
    sort_order = Column(Integer, default=0)

    opportunity = relationship("Opportunity", back_populates="benefits_list")


class Document(Base):
    """A required document for an opportunity."""
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    is_mandatory = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)

    opportunity = relationship("Opportunity", back_populates="documents")


# ── New tables for Phase 6 ──


class SourceSnapshot(Base):
    """
    Raw source data snapshot.
    Tracks the original source material used to construct an opportunity.
    """
    __tablename__ = "source_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    source_url = Column(String(500), nullable=False)
    source_type = Column(String(50), nullable=True)  # html, pdf, api, manual
    retrieved_at = Column(DateTime, nullable=False)
    content_hash = Column(String(64), nullable=True)  # SHA-256 of content
    raw_content_path = Column(String(500), nullable=True)  # Path to stored file
    content_size_bytes = Column(Integer, nullable=True)
    content_type = Column(String(100), nullable=True)  # MIME type
    http_status = Column(Integer, nullable=True)
    extraction_status = Column(String(50), default="pending")  # pending, success, failed
    extraction_notes = Column(Text, nullable=True)

    opportunity = relationship("Opportunity", back_populates="source_snapshots")


class OpportunityVersion(Base):
    """
    Version history for opportunities.
    Tracks what changed, when, and why.
    """
    __tablename__ = "opportunity_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(Integer, nullable=False)
    changed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    changed_by = Column(String(255), nullable=True)
    changed_fields = Column(JSONB, nullable=True)  # List of field names that changed
    change_reason = Column(Text, nullable=True)
    snapshot = Column(JSONB, nullable=True)  # Full snapshot of the opportunity at this version

    opportunity = relationship("Opportunity", back_populates="versions")

    __table_args__ = (
        UniqueConstraint("opportunity_id", "version_number", name="uq_opportunity_version"),
    )


class OpportunityReview(Base):
    """
    Review records for opportunities.
    Supports the human verification workflow.
    """
    __tablename__ = "opportunity_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    review_status = Column(String(50), nullable=False)  # pending, approved, rejected, needs_changes
    reviewer_notes = Column(Text, nullable=True)
    reviewed_by = Column(String(255), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    opportunity = relationship("Opportunity", back_populates="reviews")


class SourceRegistry(Base):
    """
    Registry of known official sources.
    Used to identify and classify government sources.
    """
    __tablename__ = "source_registry"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    source_type = Column(String(50), nullable=False)  # central_gov, state_gov, department, agency, recruitment, scheme_portal
    state = Column(String(100), nullable=True)  # For state-specific sources
    is_verified = Column(Boolean, default=False)
    verified_at = Column(DateTime, nullable=True)
    website_url = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class DataImportLog(Base):
    """
    Log of data import operations.
    Tracks batch imports for auditing.
    """
    __tablename__ = "data_import_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    import_batch = Column(String(255), nullable=False)  # Batch identifier
    import_type = Column(String(50), nullable=False)  # manual, automated, csv, json
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String(50), default="running")  # running, completed, failed
    total_records = Column(Integer, default=0)
    successful_records = Column(Integer, default=0)
    failed_records = Column(Integer, default=0)
    error_details = Column(JSONB, nullable=True)
    notes = Column(Text, nullable=True)


# ── Phase 9A: Admin models ──


class AdminUser(Base, TimestampMixin):
    """Admin user for dashboard authentication."""
    __tablename__ = "admin_users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(String(50), nullable=False, default="reviewer")  # admin, editor, reviewer
    is_active = Column(Boolean, default=True)
    last_login_at = Column(DateTime, nullable=True)


class AuditLog(Base):
    """Audit trail for admin actions."""
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    admin_user_id = Column(UUID(as_uuid=True), ForeignKey("admin_users.id"), nullable=True)
    admin_username = Column(String(100), nullable=True)
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(String(255), nullable=True)
    resource_name = Column(String(500), nullable=True)
    details = Column(JSONB, nullable=True)
    result = Column(String(50), default="success")  # success, failure


# ── Phase 9B: Public user accounts ──


class User(Base, TimestampMixin):
    """Public user account for opportunity seekers."""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)
    last_login_at = Column(DateTime, nullable=True)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    saved_opportunities = relationship("SavedOpportunity", back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base, TimestampMixin):
    """Persistent user profile for opportunity matching."""
    __tablename__ = "user_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    interests = Column(JSONB, default=list, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    education_level = Column(String(50), nullable=True)
    education_stream = Column(String(100), nullable=True)
    category = Column(String(50), nullable=True)
    employment_status = Column(String(50), nullable=True)
    has_business = Column(Boolean, default=False)
    business_stage = Column(String(50), nullable=True)
    business_industries = Column(JSONB, nullable=True)
    business_capital = Column(String(50), nullable=True)

    user = relationship("User", back_populates="profile")

    __table_args__ = (
        Index("ix_user_profiles_user_id", "user_id"),
    )


class SavedOpportunity(Base, TimestampMixin):
    """A user's saved/bookmarked opportunity."""
    __tablename__ = "saved_opportunities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    opportunity_id = Column(UUID(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)

    user = relationship("User", back_populates="saved_opportunities")
    opportunity = relationship("Opportunity")

    __table_args__ = (
        UniqueConstraint("user_id", "opportunity_id", name="uq_saved_opportunity_user_opp"),
        Index("ix_saved_opportunities_user_id", "user_id"),
    )
