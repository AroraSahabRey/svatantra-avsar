"""
Pydantic schemas for request/response validation.
"""

from datetime import date, datetime
from typing import List, Optional, Any
from uuid import UUID
from pydantic import BaseModel, Field, field_validator


# ── Category Schemas ──

class CategoryBase(BaseModel):
    """Base schema for opportunity category."""
    name: str
    slug: str
    description: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    sort_order: int = 0


class CategoryResponse(CategoryBase):
    """Response schema for opportunity category."""
    id: UUID
    is_active: bool

    class Config:
        from_attributes = True


# ── Official Source Schemas ──

class OfficialSourceBase(BaseModel):
    """Base schema for official source."""
    label: str
    url: str
    type: Optional[str] = None
    is_primary: bool = False


class OfficialSourceResponse(OfficialSourceBase):
    """Response schema for official source."""
    id: UUID

    class Config:
        from_attributes = True


# ── Important Date Schemas ──

class ImportantDateBase(BaseModel):
    """Base schema for important date."""
    label: str
    date: date
    date_end: Optional[date] = None
    is_tentative: bool = False


class ImportantDateResponse(ImportantDateBase):
    """Response schema for important date."""
    id: UUID

    class Config:
        from_attributes = True


# ── Benefit Schemas ──

class BenefitBase(BaseModel):
    """Base schema for benefit."""
    title: str
    description: Optional[str] = None
    amount: Optional[str] = None
    sort_order: int = 0


class BenefitResponse(BenefitBase):
    """Response schema for benefit."""
    id: UUID

    class Config:
        from_attributes = True


# ── Document Schemas ──

class DocumentBase(BaseModel):
    """Base schema for document."""
    name: str
    description: Optional[str] = None
    is_mandatory: bool = True
    sort_order: int = 0


class DocumentResponse(DocumentBase):
    """Response schema for document."""
    id: UUID

    class Config:
        from_attributes = True


# ── Eligibility Condition Schemas ──

class EligibilityConditionBase(BaseModel):
    """Base schema for eligibility condition."""
    field: str
    operator: str
    value: Optional[Any] = None
    value_type: Optional[str] = None
    group_name: Optional[str] = None
    sort_order: int = 0


class EligibilityConditionResponse(EligibilityConditionBase):
    """Response schema for eligibility condition."""
    id: UUID

    class Config:
        from_attributes = True


# ── Eligibility Rule Schemas ──

class EligibilityRuleBase(BaseModel):
    """Base schema for eligibility rule."""
    rule_group: Optional[str] = None
    description: Optional[str] = None
    logic: str = "AND"


class EligibilityRuleResponse(EligibilityRuleBase):
    """Response schema for eligibility rule."""
    id: UUID
    is_active: bool
    conditions: List[EligibilityConditionResponse] = []

    class Config:
        from_attributes = True


# ── Opportunity Schemas ──

class OpportunityBase(BaseModel):
    """Base schema for opportunity."""
    name: str
    description: Optional[str] = None
    full_description: Optional[str] = None
    type: Optional[str] = None
    scope: Optional[str] = None
    state_availability: Optional[List[str]] = None
    target_beneficiaries: Optional[str] = None
    benefits: Optional[str] = None
    required_documents: Optional[List[str]] = None
    application_process: Optional[str] = None
    application_url: Optional[str] = None
    application_opening_date: Optional[date] = None
    application_closing_date: Optional[date] = None
    exam_date: Optional[date] = None
    status: str = "active"
    is_featured: bool = False
    source_organization: Optional[str] = None
    official_website_url: Optional[str] = None
    official_notification_url: Optional[str] = None
    tags: Optional[List[str]] = None
    is_demo: bool = False


class OpportunityResponse(OpportunityBase):
    """Response schema for opportunity."""
    id: UUID
    slug: str
    category: CategoryResponse
    official_sources: List[OfficialSourceResponse] = []
    important_dates: List[ImportantDateResponse] = []
    benefits_list: List[BenefitResponse] = []
    documents: List[DocumentResponse] = []
    verification_status: str
    last_verified_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OpportunityListResponse(BaseModel):
    """Paginated response for opportunity list."""
    items: List[OpportunityResponse]
    total: int
    page: int
    per_page: int
    pages: int


# ── Profile Schemas ──

class ProfileBase(BaseModel):
    """Base schema for user profile."""
    interests: List[str]
    date_of_birth: Optional[date] = None
    state: Optional[str] = None
    district: Optional[str] = None
    education_level: Optional[str] = None
    education_stream: Optional[str] = None
    category: Optional[str] = None
    employment_status: Optional[str] = None
    has_business: bool = False
    business_stage: Optional[str] = None
    business_industries: Optional[List[str]] = []
    business_capital: Optional[str] = None

    @field_validator("education_level")
    @classmethod
    def validate_education_level(cls, v):
        if v is not None:
            valid = ["below_10th", "10th", "12th", "diploma", "undergraduate", "graduate", "postgraduate", "doctorate"]
            if v not in valid:
                raise ValueError(f"education_level must be one of: {valid}")
        return v

    @field_validator("category")
    @classmethod
    def validate_category(cls, v):
        if v is not None:
            valid = ["general", "obc", "sc", "st", "ews", "ph", "ex_servicemen"]
            if v not in valid:
                raise ValueError(f"category must be one of: {valid}")
        return v

    @field_validator("employment_status")
    @classmethod
    def validate_employment_status(cls, v):
        if v is not None:
            valid = ["student", "employed", "self_employed", "business_owner", "looking_for_work", "other"]
            if v not in valid:
                raise ValueError(f"employment_status must be one of: {valid}")
        return v

    @field_validator("business_stage")
    @classmethod
    def validate_business_stage(cls, v):
        if v is not None:
            valid = ["exploring", "planning", "launching", "operating", "expanding", "scaling"]
            if v not in valid:
                raise ValueError(f"business_stage must be one of: {valid}")
        return v

    @field_validator("business_capital")
    @classmethod
    def validate_business_capital(cls, v):
        if v is not None:
            valid = ["under_1l", "1l_5l", "5l_10l", "10l_25l", "25l_plus", "25l_50l", "50l_1cr", "above_1cr"]
            if v not in valid:
                raise ValueError(f"business_capital must be one of: {valid}")
        return v


class ProfileRequest(ProfileBase):
    """Request schema for profile submission."""
    pass


class ProfileResponse(ProfileBase):
    """Response schema for profile."""
    id: UUID
    age: Optional[int] = None
    completed: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Matching Schemas ──

class MatchRequest(BaseModel):
    """Request schema for matching."""
    profile: ProfileRequest
    categories: Optional[List[str]] = None


class RelevanceResult(BaseModel):
    """Result of relevance evaluation for a single opportunity."""
    score: float  # 0-1, for internal ranking only
    reasons: List[dict] = []
    signals: dict = {}


class DeadlineInfo(BaseModel):
    """Deadline information for an opportunity."""
    status: str  # open, upcoming, closing_soon, closed, date_unknown
    label: str
    detail: str
    days_remaining: Optional[int] = None
    is_tentative: bool = False


class EligibilityResult(BaseModel):
    """Result of eligibility evaluation for a single opportunity."""
    status: str  # likely_match, potential_match, not_matched, insufficient_information
    matched: bool
    confidence: str  # high, medium, low
    reasons: List[dict] = []
    failed_requirements: List[dict] = []
    unknown_requirements: List[dict] = []
    explanation: str = ""


class MatchResult(BaseModel):
    """A single match result."""
    opportunity: OpportunityResponse
    eligibility: EligibilityResult
    relevance: Optional[RelevanceResult] = None
    deadline: Optional[DeadlineInfo] = None


class FollowUpSuggestion(BaseModel):
    """A follow-up suggestion for profile completion."""
    field: str
    label: str
    impact: int
    opportunity_count: int
    example_opportunities: List[str] = []
    message: str


class ProfileCompleteness(BaseModel):
    """Profile completeness information."""
    percentage: float
    filled_fields: List[str]
    missing_fields: List[dict]
    category_breakdown: dict = {}


class MatchCounts(BaseModel):
    """Counts of results by eligibility status."""
    likely_match: int = 0
    potential_match: int = 0
    insufficient_information: int = 0
    not_matched: int = 0
    total: int = 0


class MatchResponse(BaseModel):
    """Response schema for matching."""
    profile_summary: dict
    results: List[MatchResult]
    counts: MatchCounts
    profile_completeness: Optional[ProfileCompleteness] = None
    follow_ups: Optional[dict] = None
    meta: dict


# ── Pagination Schema ──

class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = 1
    per_page: int = 20

    @field_validator("per_page")
    @classmethod
    def validate_per_page(cls, v):
        return min(v, 100)


# ── Error Schemas ──

class ErrorDetail(BaseModel):
    """Error detail."""
    field: Optional[str] = None
    message: str


class ErrorResponse(BaseModel):
    """Standard error response."""
    error: dict


# ── Health Schema ──

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"


# ── User Account Schemas ──

class UserRegisterRequest(BaseModel):
    """Request schema for user registration."""
    email: str
    password: str
    confirm_password: str
    display_name: Optional[str] = None

    @field_validator("email")
    @classmethod
    def validate_email(cls, v):
        if not v or "@" not in v:
            raise ValueError("Valid email address required")
        return v.lower().strip()

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserLoginRequest(BaseModel):
    """Request schema for user login."""
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v):
        return v.lower().strip()


class UserResponse(BaseModel):
    """Response schema for user (no sensitive data)."""
    id: UUID
    email: str
    display_name: Optional[str] = None
    is_active: bool
    email_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    """Response schema for user profile."""
    id: UUID
    interests: List[str] = []
    date_of_birth: Optional[date] = None
    state: Optional[str] = None
    district: Optional[str] = None
    education_level: Optional[str] = None
    education_stream: Optional[str] = None
    category: Optional[str] = None
    employment_status: Optional[str] = None
    has_business: bool = False
    business_stage: Optional[str] = None
    business_industries: Optional[List[str]] = None
    business_capital: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserProfileUpdateRequest(BaseModel):
    """Request schema for updating user profile."""
    interests: Optional[List[str]] = None
    date_of_birth: Optional[date] = None
    state: Optional[str] = None
    district: Optional[str] = None
    education_level: Optional[str] = None
    education_stream: Optional[str] = None
    category: Optional[str] = None
    employment_status: Optional[str] = None
    has_business: Optional[bool] = None
    business_stage: Optional[str] = None
    business_industries: Optional[List[str]] = None
    business_capital: Optional[str] = None

    @field_validator("education_level")
    @classmethod
    def validate_education_level(cls, v):
        if v is not None:
            valid = ["below_10th", "10th", "12th", "diploma", "undergraduate", "graduate", "postgraduate", "doctorate"]
            if v not in valid:
                raise ValueError(f"education_level must be one of: {valid}")
        return v

    @field_validator("category")
    @classmethod
    def validate_category(cls, v):
        if v is not None:
            valid = ["general", "obc", "sc", "st", "ews", "ph", "ex_servicemen"]
            if v not in valid:
                raise ValueError(f"category must be one of: {valid}")
        return v

    @field_validator("employment_status")
    @classmethod
    def validate_employment_status(cls, v):
        if v is not None:
            valid = ["student", "employed", "self_employed", "business_owner", "looking_for_work", "other"]
            if v not in valid:
                raise ValueError(f"employment_status must be one of: {valid}")
        return v

    @field_validator("business_stage")
    @classmethod
    def validate_business_stage(cls, v):
        if v is not None:
            valid = ["exploring", "planning", "launching", "operating", "expanding", "scaling"]
            if v not in valid:
                raise ValueError(f"business_stage must be one of: {valid}")
        return v

    @field_validator("business_capital")
    @classmethod
    def validate_business_capital(cls, v):
        if v is not None:
            valid = ["under_1l", "1l_5l", "5l_10l", "10l_25l", "25l_plus", "25l_50l", "50l_1cr", "above_1cr"]
            if v not in valid:
                raise ValueError(f"business_capital must be one of: {valid}")
        return v


class PasswordChangeRequest(BaseModel):
    """Request schema for changing password."""
    current_password: str
    new_password: str
    confirm_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


# ── Saved Opportunity Schemas ──

class SavedOpportunityResponse(BaseModel):
    """Response schema for a saved opportunity."""
    id: UUID
    opportunity_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    opportunity: Optional[OpportunityResponse] = None
    deadline_state: Optional[str] = None
    deadline_label: Optional[str] = None
    saved_after_update: Optional[bool] = None

    model_config = {"from_attributes": True}


class SavedOpportunitiesListResponse(BaseModel):
    """Response schema for listing saved opportunities."""
    items: List[SavedOpportunityResponse]
    total: int
    page: int = 1
    limit: int = 20
