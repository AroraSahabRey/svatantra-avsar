"""
Regression tests for production demo exclusion fix.

Verifies:
a) normal matching does NOT return is_demo=True opportunities
b) matching still returns eligible real opportunities
c) opportunity detail page resolves a real database opportunity by slug
d) detail page does not depend on REAL_OPPORTUNITIES for lookup
"""

import pytest
from datetime import date
from uuid import uuid4

from app.services.matching_service import MatchingService
from app.schemas import ProfileRequest
from app.models import (
    Opportunity, OpportunityCategory, EligibilityRule,
    EligibilityCondition, OfficialSource,
)


def _make_profile(**overrides):
    base = {
        "interests": ["exams"],
        "date_of_birth": date(2000, 1, 1),
        "state": "Maharashtra",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "employed",
        "has_business": False,
    }
    base.update(overrides)
    return ProfileRequest(**base)


async def _create_category(db, slug="test-cat", name="Test Category"):
    cat = OpportunityCategory(
        name=name, slug=slug, description="Test", icon="📝",
        color="#7c3aed", sort_order=100, is_active=True,
    )
    db.add(cat)
    await db.flush()
    return cat


async def _create_opportunity(db, category, *, name, slug, is_demo=False):
    opp = Opportunity(
        category_id=category.id, name=name, slug=slug,
        description=f"Description for {name}",
        type="competitive_exam", scope="national", status="active",
        source_organization="Test Org", official_website_url="https://example.com",
        is_demo=is_demo, pipeline_status="published",
        verification_status="unverified",
    )
    db.add(opp)
    await db.flush()

    rule = EligibilityRule(
        opportunity_id=opp.id, description="Age and education",
        logic="AND", is_active=True,
    )
    db.add(rule)
    await db.flush()

    for field, op, val, vtype in [
        ("age", "gte", 18, "number"),
        ("age", "lte", 32, "number"),
        ("education_level", "in", ["graduate", "postgraduate", "doctorate"], "list"),
    ]:
        cond = EligibilityCondition(
            rule_id=rule.id, field=field, operator=op,
            value=val, value_type=vtype,
        )
        db.add(cond)

    source = OfficialSource(
        opportunity_id=opp.id, label="Official", url="https://example.com",
        type="website", is_primary=True,
    )
    db.add(source)
    await db.commit()
    await db.refresh(opp)
    return opp


# ── Test A: matching excludes demo opportunities ──

@pytest.mark.asyncio
async def test_matching_excludes_demo_opportunities(db_session):
    """Normal matching must NOT return is_demo=True opportunities."""
    cat = await _create_category(db_session, slug="exams", name="Exams")
    real_opp = await _create_opportunity(
        db_session, cat, name="Real Exam", slug="real-exam", is_demo=False,
    )
    demo_opp = await _create_opportunity(
        db_session, cat, name="Demo Exam", slug="demo-exam", is_demo=True,
    )

    service = MatchingService(db_session)
    profile = _make_profile()
    response = await service.match_profile(profile)

    slugs = [r.opportunity.slug for r in response.results]
    assert "demo-exam" not in slugs, (
        f"Demo opportunity 'demo-exam' should not appear in matching results, "
        f"but found in: {slugs}"
    )
    assert "real-exam" in slugs, (
        f"Real opportunity 'real-exam' should appear in matching results"
    )


# ── Test B: matching returns eligible real opportunities ──

@pytest.mark.asyncio
async def test_matching_returns_real_eligible_opportunities(db_session):
    """Matching still returns real opportunities that the profile is eligible for."""
    cat = await _create_category(db_session, slug="exams", name="Exams")
    opp = await _create_opportunity(
        db_session, cat, name="SSC CGL", slug="ssc-cgl-real", is_demo=False,
    )

    service = MatchingService(db_session)
    profile = _make_profile(education_level="graduate")
    response = await service.match_profile(profile)

    slugs = [r.opportunity.slug for r in response.results]
    assert "ssc-cgl-real" in slugs
    assert any(r.eligibility.status == "likely_match" for r in response.results)


# ── Test C: detail page resolves real DB opportunity by slug ──

@pytest.mark.asyncio
async def test_detail_page_resolves_real_opportunity_by_slug(client, db_session):
    """GET /opportunities/{slug} returns 200 for a real database opportunity."""
    cat = await _create_category(db_session, slug="test-detail", name="Detail Test")
    await _create_opportunity(
        db_session, cat, name="Unique Detail Opportunity",
        slug="unique-detail-opportunity", is_demo=False,
    )

    response = await client.get("/opportunities/unique-detail-opportunity")
    assert response.status_code == 200
    assert "Unique Detail Opportunity" in response.text


# ── Test D: detail page does not depend on REAL_OPPORTUNITIES ──

@pytest.mark.asyncio
async def test_detail_page_notdependent_on_real_opportunities_list(client, db_session):
    """Detail page works for a slug that exists only in DB, not in REAL_OPPORTUNITIES."""
    cat = await _create_category(db_session, slug="test-dbonly", name="DB Only Test")
    await _create_opportunity(
        db_session, cat, name="DB Only Opportunity",
        slug="db-only-opportunity", is_demo=False,
    )

    response = await client.get("/opportunities/db-only-opportunity")
    assert response.status_code == 200
    assert "DB Only Opportunity" in response.text


@pytest.mark.asyncio
async def test_detail_page_returns_404_for_nonexistent_slug(client, db_session):
    """Detail page returns 404 for a slug that doesn't exist in DB or REAL_OPPORTUNITIES."""
    response = await client.get("/opportunities/this-slug-does-not-exist-anywhere")
    assert response.status_code == 404


# ── Test E: demo opportunity from conftest still resolves via DB ──

@pytest.mark.asyncio
async def test_demo_opportunity_detail_page_works(client, db_session):
    """Detail page resolves demo opportunities that are in the database."""
    cat = await _create_category(db_session, slug="test-demo", name="Demo Test")
    await _create_opportunity(
        db_session, cat, name="Demo Opportunity",
        slug="demo-slug-test", is_demo=True,
    )

    response = await client.get("/opportunities/demo-slug-test")
    assert response.status_code == 200
    assert "Demo Opportunity" in response.text
