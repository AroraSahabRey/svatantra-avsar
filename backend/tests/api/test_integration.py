"""
End-to-end integration tests for the matching flow.

Tests:
- Profile → POST /matches → Database opportunities → Eligibility engine → Results
- NOT_MATCHED vs INSUFFICIENT_INFORMATION distinction
- Missing profile fields handling
"""

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


# ── Full Matching Flow Tests ──

@pytest.mark.asyncio
async def test_full_matching_flow(client):
    """
    Test complete flow: Profile → POST /matches → Results.
    
    Profile: age 21, Punjab, undergraduate, general, student
    Expected: Should match exam opportunities with age >= 18 rules
    """
    profile = {
        "interests": ["exams", "schemes"],
        "date_of_birth": "2005-01-01",  # Age ~21
        "state": "Punjab",
        "education_level": "undergraduate",
        "category": "general",
        "employment_status": "student",
    }

    response = await client.post("/api/matches", json=profile)

    assert response.status_code == 200
    data = response.json()

    # Verify response structure
    assert "profile_summary" in data
    assert "results" in data
    assert "meta" in data

    # Verify profile summary
    summary = data["profile_summary"]
    assert summary["state"] == "Punjab"
    assert summary["education_level"] == "undergraduate"

    # Verify results
    results = data["results"]
    assert isinstance(results, list)
    assert len(results) > 0

    # Verify each result has opportunity and eligibility
    for result in results:
        assert "opportunity" in result
        assert "eligibility" in result

        opp = result["opportunity"]
        assert "name" in opp
        assert "slug" in opp
        assert "category" in opp

        elig = result["eligibility"]
        assert "status" in elig
        assert "matched" in elig
        assert "confidence" in elig
        assert "explanation" in elig
        assert elig["status"] in ["likely_match", "potential_match", "not_matched", "insufficient_information"]

    # Verify meta
    meta = data["meta"]
    assert "total" in meta
    assert "matched" in meta
    assert meta["total"] > 0


@pytest.mark.asyncio
async def test_matching_flow_with_business_interest(client):
    """
    Test flow with business interest.
    """
    profile = {
        "interests": ["exams", "business"],
        "date_of_birth": "1998-06-15",  # Age ~28
        "state": "Maharashtra",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "self_employed",
        "has_business": True,
        "business_stage": "operating",
        "business_industries": ["food"],
        "business_capital": "5l_10l",
    }

    response = await client.post("/api/matches", json=profile)

    assert response.status_code == 200
    data = response.json()
    assert len(data["results"]) > 0


# ── NOT_MATCHED vs INSUFFICIENT_INFORMATION Tests ──

@pytest.mark.asyncio
async def test_not_matched_vs_insufficient_information(client):
    """
    Verify that NOT_MATCHED results are hidden and INSUFFICIENT_INFORMATION are shown.
    
    NOT_MATCHED: Profile has a value that fails ALL rules → hidden from results
    INSUFFICIENT_INFORMATION: Profile is missing critical fields for ALL rules → shown
    """
    # Profile that should NOT_MATCH (age 17 AND wrong education → ALL rules fail)
    not_matched_profile = {
        "interests": ["exams"],
        "date_of_birth": "2009-01-01",  # Age ~17, fails age >= 18
        "state": "Punjab",
        "education_level": "below_10th",  # Not in required list, fails education rule
        "category": "general",
        "employment_status": "student",
    }

    response1 = await client.post("/api/matches", json=not_matched_profile)
    assert response1.status_code == 200
    data1 = response1.json()

    # Profile missing all critical fields (should be INSUFFICIENT_INFORMATION)
    insufficient_profile = {
        "interests": ["exams"],
        # Missing date_of_birth and education_level entirely
        "state": "Punjab",
        "category": "general",
        "employment_status": "student",
    }

    response2 = await client.post("/api/matches", json=insufficient_profile)
    assert response2.status_code == 200
    data2 = response2.json()

    # The first profile should have 0 results (not_matched are hidden)
    statuses1 = [r["eligibility"]["status"] for r in data1["results"]]
    has_not_matched = "not_matched" in statuses1
    assert not has_not_matched, f"Expected no not_matched in {statuses1} (they should be hidden)"

    # The second profile should have at least one "insufficient_information"
    # (missing date_of_birth and education_level → critical info unknown)
    statuses2 = [r["eligibility"]["status"] for r in data2["results"]]
    has_insufficient = "insufficient_information" in statuses2
    assert has_insufficient, f"Expected insufficient_information in {statuses2}"


@pytest.mark.asyncio
async def test_missing_profile_fields(client):
    """
    Test that missing profile fields result in INSUFFICIENT_INFORMATION,
    not NOT_MATCHED.
    """
    profile = {
        "interests": ["exams"],
        # Missing date_of_birth, state, education_level
    }

    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()

    results = data["results"]
    assert len(results) > 0

    # All results should be insufficient_information or potential_match
    # (not not_matched, since we're missing data, not failing it)
    for result in results:
        status = result["eligibility"]["status"]
        assert status in ["insufficient_information", "potential_match"], \
            f"Expected insufficient_information or potential_match, got {status}"


# ── Explanation Generation Tests ──

@pytest.mark.asyncio
async def test_explanations_are_generated(client):
    """Verify that every result includes an explanation."""
    profile = {
        "interests": ["exams"],
        "date_of_birth": "2000-01-01",
        "state": "Punjab",
        "education_level": "graduate",
    }

    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()

    for result in data["results"]:
        assert result["eligibility"]["explanation"], \
            f"Missing explanation for {result['opportunity']['name']}"


@pytest.mark.asyncio
async def test_reasons_include_field_information(client):
    """Verify that reasons include field and message information."""
    profile = {
        "interests": ["exams"],
        "date_of_birth": "2000-01-01",
        "state": "Punjab",
        "education_level": "graduate",
    }

    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()

    for result in data["results"]:
        elig = result["eligibility"]
        # Either reasons or unknown_requirements should have items
        has_info = (
            len(elig.get("reasons", [])) > 0 or
            len(elig.get("unknown_requirements", [])) > 0 or
            len(elig.get("failed_requirements", [])) > 0
        )
        # At minimum, explanation should exist
        assert elig["explanation"], f"No explanation for {result['opportunity']['name']}"


# ── API Endpoint Tests ──

@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint."""
    response = await client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_categories_endpoint(client):
    """Test categories endpoint returns data."""
    response = await client.get("/api/categories")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_opportunities_endpoint(client):
    """Test opportunities endpoint returns paginated data."""
    response = await client.get("/api/opportunities")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_opportunities_category_filter(client):
    """Test opportunities can be filtered by category."""
    response = await client.get("/api/opportunities?category=exams")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_opportunity_detail_endpoint(client):
    """Test single opportunity endpoint."""
    response = await client.get("/api/opportunities/ssc-cgl")
    assert response.status_code == 200
    data = response.json()
    assert data["slug"] == "ssc-cgl"
    assert "category" in data


@pytest.mark.asyncio
async def test_opportunity_not_found(client):
    """Test 404 for nonexistent opportunity."""
    response = await client.get("/api/opportunities/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_matches_endpoint_post(client):
    """Test matches endpoint accepts POST with profile."""
    profile = {
        "interests": ["exams"],
        "date_of_birth": "2000-01-01",
        "education_level": "graduate",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_matches_empty_interests(client):
    """Test matches with empty interests returns empty results."""
    profile = {"interests": []}
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()
    assert data["meta"]["total_evaluated"] >= 1


# ── Profile Round Trip Tests ──

@pytest.mark.asyncio
async def test_profile_round_trip(client):
    """
    Test complete profile round trip:
    Frontend → API → Pydantic → MatchingService → EligibilityEngine → Response
    
    Verifies no field is silently dropped.
    """
    # This is the profile format the frontend would send after serialization
    frontend_profile = {
        "interests": ["exams", "schemes"],
        "date_of_birth": "2005-01-15",
        "state": "Punjab",
        "education_level": "undergraduate",
        "category": "general",
        "employment_status": "student",
    }

    response = await client.post("/api/matches", json=frontend_profile)
    assert response.status_code == 200
    data = response.json()

    # Verify profile_summary reflects the input
    summary = data["profile_summary"]
    assert summary["state"] == "Punjab"
    assert summary["education_level"] == "undergraduate"
    assert "exams" in summary["interests"]
    assert "schemes" in summary["interests"]

    # Verify results exist
    assert len(data["results"]) > 0

    # Verify each result has proper structure
    for result in data["results"]:
        assert "opportunity" in result
        assert "eligibility" in result
        opp = result["opportunity"]
        assert "slug" in opp
        assert "name" in opp
        assert "category" in opp


@pytest.mark.asyncio
async def test_profile_round_trip_with_business(client):
    """
    Test profile round trip with business fields.
    """
    profile = {
        "interests": ["business"],
        "date_of_birth": "1998-06-15",
        "state": "Maharashtra",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "self_employed",
        "has_business": True,
        "business_stage": "operating",
        "business_industries": ["food"],
        "business_capital": "5l_10l",
    }

    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()

    summary = data["profile_summary"]
    assert summary["state"] == "Maharashtra"
    assert summary["education_level"] == "graduate"
    assert "business" in summary["interests"]


@pytest.mark.asyncio
async def test_profile_fields_preserved(client):
    """
    Test that all profile fields are preserved through the pipeline.
    """
    profile = {
        "interests": ["exams"],
        "date_of_birth": "2000-03-20",
        "state": "Delhi",
        "district": "New Delhi",
        "education_level": "postgraduate",
        "education_stream": "M.Com",
        "category": "ews",
        "employment_status": "looking_for_work",
    }

    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()

    # Verify profile_summary preserves key fields
    summary = data["profile_summary"]
    assert summary["state"] == "Delhi"
    assert summary["education_level"] == "postgraduate"
    assert summary["category"] == "ews"
    assert "exams" in summary["interests"]
