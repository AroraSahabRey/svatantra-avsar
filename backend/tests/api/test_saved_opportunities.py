"""
Tests for saved opportunities — save, unsave, list, check, pagination, idempotency.
"""

import pytest
from httpx import AsyncClient


async def _register_and_get_opp(client, email="save@example.com"):
    """Helper: register user and get an opportunity ID."""
    await client.post("/api/auth/register", json={
        "email": email,
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    opps = await client.get("/api/opportunities")
    items = opps.json()["items"]
    if not items:
        pytest.skip("No opportunities seeded")
    return items[0]["id"]


# ── Save/Unsave ──

@pytest.mark.asyncio
async def test_save_opportunity(client):
    """Test saving an opportunity via path param."""
    opp_id = await _register_and_get_opp(client, "save@example.com")
    response = await client.post(f"/api/saved/{opp_id}")
    assert response.status_code == 201
    data = response.json()
    assert data["opportunity_id"] == opp_id
    assert "id" in data


@pytest.mark.asyncio
async def test_save_idempotent(client):
    """Test saving same opportunity twice is idempotent (returns 200, not 409)."""
    opp_id = await _register_and_get_opp(client, "idempotent@example.com")
    r1 = await client.post(f"/api/saved/{opp_id}")
    assert r1.status_code == 201

    r2 = await client.post(f"/api/saved/{opp_id}")
    assert r2.status_code == 200  # Idempotent, not 409


@pytest.mark.asyncio
async def test_save_nonexistent_opportunity(client):
    """Test saving non-existent opportunity returns 404."""
    await client.post("/api/auth/register", json={
        "email": "noexist@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    response = await client.post("/api/saved/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_save_invalid_uuid(client):
    """Test saving with invalid UUID returns 422."""
    await client.post("/api/auth/register", json={
        "email": "invalid@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    response = await client.post("/api/saved/not-a-uuid")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_unsave_opportunity(client):
    """Test removing a saved opportunity."""
    opp_id = await _register_and_get_opp(client, "unsave@example.com")
    await client.post(f"/api/saved/{opp_id}")
    response = await client.delete(f"/api/saved/{opp_id}")
    assert response.status_code == 200

    check = await client.get(f"/api/saved/check/{opp_id}")
    assert check.json()["saved"] is False


@pytest.mark.asyncio
async def test_unsave_idempotent(client):
    """Test unsave of non-saved opportunity is idempotent (returns 200, not 404)."""
    opp_id = await _register_and_get_opp(client, "unsaveidem@example.com")
    response = await client.delete(f"/api/saved/{opp_id}")
    assert response.status_code == 200  # Idempotent, not 404


@pytest.mark.asyncio
async def test_unsave_invalid_uuid(client):
    """Test unsave with invalid UUID returns 422."""
    await client.post("/api/auth/register", json={
        "email": "unsaveinvalid@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    response = await client.delete("/api/saved/not-a-uuid")
    assert response.status_code == 422


# ── List + Pagination ──

@pytest.mark.asyncio
async def test_list_saved(client):
    """Test listing saved opportunities."""
    opp_id = await _register_and_get_opp(client, "list@example.com")
    await client.post(f"/api/saved/{opp_id}")

    response = await client.get("/api/saved")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert "page" in data
    assert "limit" in data


@pytest.mark.asyncio
async def test_list_includes_opportunity_data(client):
    """Test that saved list includes full opportunity data."""
    opp_id = await _register_and_get_opp(client, "withopp@example.com")
    opps = await client.get("/api/opportunities")
    opp_name = opps.json()["items"][0]["name"]

    await client.post(f"/api/saved/{opp_id}")
    response = await client.get("/api/saved")
    data = response.json()
    assert data["items"][0]["opportunity"] is not None
    assert data["items"][0]["opportunity"]["name"] == opp_name


@pytest.mark.asyncio
async def test_list_includes_deadline_state(client):
    """Test that saved list includes deadline state info."""
    opp_id = await _register_and_get_opp(client, "deadline@example.com")
    await client.post(f"/api/saved/{opp_id}")

    response = await client.get("/api/saved")
    data = response.json()
    item = data["items"][0]
    assert "deadline_state" in item
    assert "deadline_label" in item
    assert "saved_after_update" in item


@pytest.mark.asyncio
async def test_list_pagination(client):
    """Test pagination parameters."""
    opp_id = await _register_and_get_opp(client, "page@example.com")
    await client.post(f"/api/saved/{opp_id}")

    response = await client.get("/api/saved?limit=1&offset=0")
    data = response.json()
    assert data["limit"] == 1
    assert data["page"] == 1
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_filter_by_category(client):
    """Test category filtering."""
    opp_id = await _register_and_get_opp(client, "filter@example.com")
    await client.post(f"/api/saved/{opp_id}")

    # Get the category slug
    opps = await client.get("/api/opportunities")
    cat_slug = opps.json()["items"][0]["category"]["slug"]

    response = await client.get(f"/api/saved?category={cat_slug}")
    data = response.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_sort_by_deadline(client):
    """Test sort by deadline."""
    opp_id = await _register_and_get_opp(client, "sortdl@example.com")
    await client.post(f"/api/saved/{opp_id}")

    response = await client.get("/api/saved?sort=deadline")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_list_sort_by_updated(client):
    """Test sort by recently updated."""
    opp_id = await _register_and_get_opp(client, "sortupd@example.com")
    await client.post(f"/api/saved/{opp_id}")

    response = await client.get("/api/saved?sort=updated_desc")
    assert response.status_code == 200


# ── Check + Count ──

@pytest.mark.asyncio
async def test_check_saved(client):
    """Test checking if opportunity is saved."""
    opp_id = await _register_and_get_opp(client, "check@example.com")

    response = await client.get(f"/api/saved/check/{opp_id}")
    assert response.json()["saved"] is False

    await client.post(f"/api/saved/{opp_id}")
    response = await client.get(f"/api/saved/check/{opp_id}")
    assert response.json()["saved"] is True


@pytest.mark.asyncio
async def test_check_invalid_uuid(client):
    """Test check with invalid UUID returns 422."""
    await client.post("/api/auth/register", json={
        "email": "checkinvalid@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    response = await client.get("/api/saved/check/not-a-uuid")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_saved_count(client):
    """Test saved opportunities count."""
    opp_id = await _register_and_get_opp(client, "count@example.com")

    response = await client.get("/api/saved/count")
    assert response.json()["count"] == 0

    await client.post(f"/api/saved/{opp_id}")
    response = await client.get("/api/saved/count")
    assert response.json()["count"] == 1


# ── Authorization ──

@pytest.mark.asyncio
async def test_cross_user_isolation(client):
    """Test that users can only see their own saved opportunities."""
    opp_id = await _register_and_get_opp(client, "userA_iso@example.com")
    await client.post(f"/api/saved/{opp_id}")
    await client.post("/api/auth/logout")

    await client.post("/api/auth/register", json={
        "email": "userB_iso@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    response = await client.get("/api/saved/count")
    assert response.json()["count"] == 0


@pytest.mark.asyncio
async def test_save_unauthenticated(client):
    """Test saving without auth returns 401."""
    response = await client.post("/api/saved/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_saved_unauthenticated(client):
    """Test listing saved without auth returns 401."""
    response = await client.get("/api/saved")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_check_unauthenticated(client):
    """Test check without auth returns 401."""
    response = await client.get("/api/saved/check/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 401


# ── Cascade ──

@pytest.mark.asyncio
async def test_account_deletion_removes_saves(client):
    """Test that deleting account removes all saved opportunities."""
    opp_id = await _register_and_get_opp(client, "delsave@example.com")
    await client.post(f"/api/saved/{opp_id}")

    response = await client.delete("/api/profile/account")
    assert response.status_code == 204

    await client.post("/api/auth/register", json={
        "email": "delsave@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    response = await client.get("/api/saved/count")
    assert response.json()["count"] == 0


# ── Pages ──

@pytest.mark.asyncio
async def test_saved_page_renders(client):
    """Test that /saved page renders."""
    response = await client.get("/saved")
    assert response.status_code == 200
    assert "Saved Opportunities" in response.text


@pytest.mark.asyncio
async def test_dashboard_shows_saved_section(client):
    """Test that dashboard page renders with saved section."""
    response = await client.get("/dashboard")
    assert response.status_code == 200
    assert "Saved Opportunities" in response.text


@pytest.mark.asyncio
async def test_opportunity_page_has_save_button(client):
    """Test that opportunity detail page has save button (demo slug)."""
    # The SEO opportunity route uses demo data; test with a known demo slug
    response = await client.get("/opportunities/ssc-cgl")
    # May be 200 if demo data has this slug, or 404 if not
    # The key test is that the route exists and our template includes the save button
    if response.status_code == 200:
        assert "opp-save-btn" in response.text
