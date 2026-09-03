"""
Pytest configuration for backend tests.
"""

import pytest
import pytest_asyncio
from datetime import date, datetime, timedelta
from typing import AsyncGenerator
from uuid import uuid4

from httpx import AsyncClient, ASGITransport
from sqlalchemy import select, JSON
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.dialects.postgresql import JSONB

# Make JSONB compile as JSON for SQLite (test dialect)
@compiles(JSONB, "sqlite")
def compile_jsonb_sqlite(type_, compiler, **kw):
    return "JSON"


from app.main import app
from app.core.database import Base, get_db
from app.models import (
    OpportunityCategory,
    Opportunity,
    EligibilityRule,
    EligibilityCondition,
    OfficialSource,
)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    # Use SQLite for testing
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    
    async with session_factory() as session:
        yield session
    
    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client with test database."""
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    # Seed basic test data for API tests
    category = OpportunityCategory(
        name="Competitive Exams",
        slug="exams",
        description="Government competitive examinations",
        icon="📝",
        color="#7c3aed",
        sort_order=1,
        is_active=True,
    )
    db_session.add(category)
    await db_session.flush()
    
    opp = Opportunity(
        category_id=category.id,
        name="SSC Combined Graduate Level Examination",
        slug="ssc-cgl",
        description="Test examination for graduate level government recruitment.",
        type="competitive_exam",
        scope="national",
        status="active",
        source_organization="Staff Selection Commission",
        official_website_url="https://ssc.nic.in",
        is_demo=False,
        verification_status="verified",
        pipeline_status="published",
        tags=["ssc", "graduate", "government"],
    )
    db_session.add(opp)
    await db_session.flush()
    
    source = OfficialSource(
        opportunity_id=opp.id,
        label="Official Website",
        url="https://ssc.nic.in",
        type="website",
        is_primary=True,
    )
    db_session.add(source)
    
    # Add eligibility rules so matching tests work
    age_rule = EligibilityRule(
        opportunity_id=opp.id,
        rule_group="basic",
        description="Age must be 18 or above",
        logic="AND",
        is_active=True,
    )
    db_session.add(age_rule)
    await db_session.flush()
    
    age_condition = EligibilityCondition(
        rule_id=age_rule.id,
        field="age",
        operator="gte",
        value=18,
        value_type="integer",
    )
    db_session.add(age_condition)
    
    edu_rule = EligibilityRule(
        opportunity_id=opp.id,
        rule_group="education",
        description="Education level required",
        logic="AND",
        is_active=True,
    )
    db_session.add(edu_rule)
    await db_session.flush()
    
    edu_condition = EligibilityCondition(
        rule_id=edu_rule.id,
        field="education_level",
        operator="in",
        value=["undergraduate", "graduate", "postgraduate", "doctorate"],
        value_type="string",
    )
    db_session.add(edu_condition)
    
    await db_session.commit()
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_category(db_session: AsyncSession) -> OpportunityCategory:
    """Create a test category."""
    category = OpportunityCategory(
        name="Test Category",
        slug="exams",
        description="A test category",
        icon="📝",
        color="#7c3aed",
        sort_order=1,
        is_active=True,
    )
    db_session.add(category)
    await db_session.commit()
    await db_session.refresh(category)
    return category


@pytest_asyncio.fixture
async def test_opportunity(db_session: AsyncSession, test_category: OpportunityCategory) -> Opportunity:
    """Create a test opportunity."""
    opportunity = Opportunity(
        category_id=test_category.id,
        name="SSC Combined Graduate Level Examination",
        slug="ssc-cgl-test",
        description="Test examination for government recruitment.",
        type="competitive_exam",
        scope="national",
        status="active",
        source_organization="Staff Selection Commission",
        official_website_url="https://ssc.nic.in",
        is_demo=False,
        verification_status="unverified",
        pipeline_status="published",
        tags=["ssc", "graduate", "government"],
    )
    db_session.add(opportunity)
    await db_session.commit()
    await db_session.refresh(opportunity)
    
    # Add official source
    source = OfficialSource(
        opportunity_id=opportunity.id,
        label="Official Website",
        url="https://ssc.nic.in",
        type="website",
        is_primary=True,
    )
    db_session.add(source)
    await db_session.commit()
    
    return opportunity


@pytest_asyncio.fixture
async def expired_opportunity(db_session: AsyncSession, test_category: OpportunityCategory) -> Opportunity:
    """Create an expired opportunity."""
    opportunity = Opportunity(
        category_id=test_category.id,
        name="Expired Opportunity",
        slug="expired-opportunity",
        description="An expired opportunity.",
        type="competitive_exam",
        scope="national",
        status="closed",
        application_closing_date=datetime.utcnow().date() - timedelta(days=30),
        is_demo=False,
        verification_status="unverified",
        pipeline_status="published",
    )
    db_session.add(opportunity)
    await db_session.commit()
    await db_session.refresh(opportunity)
    
    return opportunity
