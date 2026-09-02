"""
Tests for API endpoints.
"""

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint."""
    response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_root(client):
    """Test root endpoint."""
    response = await client.get("/")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_categories(client):
    """Test get categories endpoint."""
    response = await client.get("/api/categories")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_opportunities(client):
    """Test get opportunities endpoint."""
    response = await client.get("/api/opportunities")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "per_page" in data
    assert "pages" in data


@pytest.mark.asyncio
async def test_get_opportunities_with_category_filter(client):
    """Test get opportunities with category filter."""
    response = await client.get("/api/opportunities?category=exams")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data


@pytest.mark.asyncio
async def test_get_opportunities_with_pagination(client):
    """Test get opportunities with pagination."""
    response = await client.get("/api/opportunities?page=1&per_page=5")
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["per_page"] == 5


@pytest.mark.asyncio
async def test_get_opportunity_not_found(client):
    """Test get opportunity by slug - not found."""
    response = await client.get("/api/opportunities/nonexistent-slug")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_match_opportunities(client):
    """Test match opportunities endpoint."""
    profile = {
        "interests": ["exams", "schemes"],
        "date_of_birth": "2000-01-01",
        "state": "Punjab",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "student",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()
    assert "profile_summary" in data
    assert "results" in data
    assert "meta" in data


@pytest.mark.asyncio
async def test_match_opportunities_empty_profile(client):
    """Test match opportunities with empty profile."""
    profile = {
        "interests": ["exams"],
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 200
    data = response.json()
    assert "results" in data


@pytest.mark.asyncio
async def test_match_opportunities_invalid_education(client):
    """Test match opportunities with invalid education level."""
    profile = {
        "interests": ["exams"],
        "education_level": "invalid_level",
    }
    response = await client.post("/api/matches", json=profile)
    assert response.status_code == 422  # Validation error
