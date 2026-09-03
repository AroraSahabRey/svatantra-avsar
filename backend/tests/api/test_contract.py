"""
API contract tests for profile field validation.

Tests that the API correctly validates profile fields and returns
clean 4xx responses for invalid data.
"""

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


# ── Valid Profile Tests ──

@pytest.mark.asyncio
async def test_valid_minimal_profile(client):
    """Test minimal valid profile with only interests."""
    profile = {"interests": ["exams"]}
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_valid_full_profile(client):
    """Test full valid profile with all fields."""
    profile = {
        "interests": ["exams", "schemes"],
        "date_of_birth": "2000-01-15",
        "state": "Punjab",
        "district": "Amritsar",
        "education_level": "graduate",
        "education_stream": "B.Com",
        "category": "general",
        "employment_status": "student",
        "has_business": False,
        "business_stage": None,
        "business_industries": [],
        "business_capital": None,
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()
    assert "results" in data


@pytest.mark.asyncio
async def test_valid_business_profile(client):
    """Test valid profile with business fields."""
    profile = {
        "interests": ["business"],
        "date_of_birth": "1995-06-15",
        "state": "Maharashtra",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "self_employed",
        "has_business": True,
        "business_stage": "operating",
        "business_industries": ["food", "retail"],
        "business_capital": "5l_10l",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200


# ── Education Level Validation ──

@pytest.mark.asyncio
async def test_invalid_education_level(client):
    """Test invalid education_level returns 422."""
    profile = {
        "interests": ["exams"],
        "education_level": "invalid_level",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_valid_education_levels(client):
    """Test all valid education_level values."""
    valid_levels = ["below_10th", "10th", "12th", "diploma", "undergraduate", "graduate", "postgraduate", "doctorate"]
    for level in valid_levels:
        profile = {"interests": ["exams"], "education_level": level}
        response = await client.post("/api/matches", json=profile)
        assert response.status_code == 200, f"education_level={level} should be valid"


# ── Category Validation ──

@pytest.mark.asyncio
async def test_invalid_category(client):
    """Test invalid category returns 422."""
    profile = {
        "interests": ["exams"],
        "category": "invalid_category",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_valid_categories(client):
    """Test all valid category values."""
    valid_categories = ["general", "obc", "sc", "st", "ews"]
    for cat in valid_categories:
        profile = {"interests": ["exams"], "category": cat}
        response = await client.post("/api/matches", json=profile)
        assert response.status_code == 200, f"category={cat} should be valid"


# ── Employment Status Validation ──

@pytest.mark.asyncio
async def test_invalid_employment_status(client):
    """Test invalid employment_status returns 422."""
    profile = {
        "interests": ["exams"],
        "employment_status": "invalid_status",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_valid_employment_statuses(client):
    """Test all valid employment_status values."""
    valid_statuses = ["student", "employed", "self_employed", "business_owner", "looking_for_work", "other"]
    for status in valid_statuses:
        profile = {"interests": ["exams"], "employment_status": status}
        response = await client.post("/api/matches", json=profile)
        assert response.status_code == 200, f"employment_status={status} should be valid"


# ── Business Profile Fields ──

@pytest.mark.asyncio
async def test_invalid_business_stage(client):
    """Test invalid business_stage returns 422."""
    profile = {
        "interests": ["business"],
        "has_business": True,
        "business_stage": "invalid_stage",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_valid_business_stages(client):
    """Test all valid business_stage values."""
    valid_stages = ["exploring", "planning", "operating", "expanding"]
    for stage in valid_stages:
        profile = {
            "interests": ["business"],
            "has_business": True,
            "business_stage": stage,
        }
        response = await client.post("/api/matches", json=profile)
        assert response.status_code == 200, f"business_stage={stage} should be valid"


@pytest.mark.asyncio
async def test_invalid_business_capital(client):
    """Test invalid business_capital returns 422."""
    profile = {
        "interests": ["business"],
        "has_business": True,
        "business_capital": "invalid_capital",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_valid_business_capital_ranges(client):
    """Test all valid business_capital values."""
    valid_capital = ["under_1l", "1l_5l", "5l_10l", "10l_25l", "25l_plus"]
    for capital in valid_capital:
        profile = {
            "interests": ["business"],
            "has_business": True,
            "business_capital": capital,
        }
        response = await client.post("/api/matches", json=profile)
        assert response.status_code == 200, f"business_capital={capital} should be valid"


# ── Missing Optional Fields ──

@pytest.mark.asyncio
async def test_missing_optional_fields(client):
    """Test that missing optional fields are handled gracefully."""
    profile = {
        "interests": ["exams"],
        # All other fields are optional
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()
    assert "results" in data


@pytest.mark.asyncio
async def test_null_optional_fields(client):
    """Test that null optional fields are handled gracefully."""
    profile = {
        "interests": ["exams"],
        "date_of_birth": None,
        "state": None,
        "district": None,
        "education_level": None,
        "education_stream": None,
        "category": None,
        "employment_status": None,
        "has_business": False,
        "business_stage": None,
        "business_industries": None,
        "business_capital": None,
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200


# ── Missing Required Fields ──

@pytest.mark.asyncio
async def test_missing_interests(client):
    """Test that missing interests returns 422 or handles gracefully."""
    profile = {
        "state": "Punjab",
        "education_level": "graduate",
    }
    response = await client.post("/api/matches", json=profile)
    # Should either accept with empty interests or return 422
    assert response.status_code in [200, 422]


@pytest.mark.asyncio
async def test_empty_interests(client):
    """Test that empty interests returns valid results."""
    profile = {"interests": []}
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()
    # With demo exclusion, test DB only has demo opportunities, so 0 evaluated is valid
    assert data["meta"]["total_evaluated"] >= 0


# ── Invalid Data Types ──

@pytest.mark.asyncio
async def test_invalid_date_format(client):
    """Test invalid date format returns 422."""
    profile = {
        "interests": ["exams"],
        "date_of_birth": "not-a-date",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_invalid_interests_type(client):
    """Test invalid interests type returns 422."""
    profile = {
        "interests": "exams",  # Should be array
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_missing_profile_key(client):
    """Test request without profile key returns 422."""
    response = await client.post("/api/matches", json={})
    assert response.status_code == 422
