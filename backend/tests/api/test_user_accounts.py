"""
Tests for public user accounts — registration, login, profile, security.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_register_success(client):
    """Test successful user registration."""
    response = await client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
        "display_name": "Test User",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["display_name"] == "Test User"
    assert data["is_active"] is True
    assert "id" in data
    # Password must never be returned
    assert "password" not in data
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_creates_profile(client):
    """Test that registration creates an empty profile."""
    await client.post("/api/auth/register", json={
        "email": "profile@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.get("/api/auth/me")
    assert response.status_code == 200

    profile_response = await client.get("/api/profile")
    assert profile_response.status_code == 200
    profile = profile_response.json()
    assert profile["interests"] == []


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    """Test duplicate email is rejected."""
    await client.post("/api/auth/register", json={
        "email": "dup@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.post("/api/auth/register", json={
        "email": "dup@example.com",
        "password": "AnotherPass1",
        "confirm_password": "AnotherPass1",
    })
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_password_mismatch(client):
    """Test password confirmation mismatch."""
    response = await client.post("/api/auth/register", json={
        "email": "mismatch@example.com",
        "password": "SecurePass1",
        "confirm_password": "DifferentPass1",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_weak_password(client):
    """Test weak password validation."""
    # Too short
    response = await client.post("/api/auth/register", json={
        "email": "weak@example.com",
        "password": "Ab1",
        "confirm_password": "Ab1",
    })
    assert response.status_code == 422

    # No uppercase
    response = await client.post("/api/auth/register", json={
        "email": "weak2@example.com",
        "password": "nouppercase1",
        "confirm_password": "nouppercase1",
    })
    assert response.status_code == 422

    # No digit
    response = await client.post("/api/auth/register", json={
        "email": "weak3@example.com",
        "password": "NoDigitHere",
        "confirm_password": "NoDigitHere",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_email(client):
    """Test invalid email format."""
    response = await client.post("/api/auth/register", json={
        "email": "not-an-email",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client):
    """Test successful login."""
    await client.post("/api/auth/register", json={
        "email": "login@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    # Logout first
    await client.post("/api/auth/logout")

    # Login
    response = await client.post("/api/auth/login", json={
        "email": "login@example.com",
        "password": "SecurePass1",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "login@example.com"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client):
    """Test login with wrong password."""
    await client.post("/api/auth/register", json={
        "email": "loginfail@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    await client.post("/api/auth/logout")

    response = await client.post("/api/auth/login", json={
        "email": "loginfail@example.com",
        "password": "WrongPassword1",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    """Test login with non-existent email."""
    response = await client.post("/api/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "SecurePass1",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout(client):
    """Test logout clears session."""
    await client.post("/api/auth/register", json={
        "email": "logout@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.post("/api/auth/logout")
    assert response.status_code == 200

    # After logout, /me should fail
    response = await client.get("/api/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_authenticated(client):
    """Test /me endpoint returns current user."""
    await client.post("/api/auth/register", json={
        "email": "me@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
        "display_name": "Me User",
    })

    response = await client.get("/api/auth/me")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me@example.com"
    assert data["display_name"] == "Me User"
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_me_unauthenticated(client):
    """Test /me requires authentication."""
    response = await client.get("/api/auth/me")
    assert response.status_code == 401


# ── Profile Tests ──


@pytest.mark.asyncio
async def test_get_profile(client):
    """Test getting user profile."""
    await client.post("/api/auth/register", json={
        "email": "getprofile@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.get("/api/profile")
    assert response.status_code == 200
    data = response.json()
    assert "interests" in data
    assert data["interests"] == []


@pytest.mark.asyncio
async def test_update_profile(client):
    """Test updating user profile."""
    await client.post("/api/auth/register", json={
        "email": "updateprofile@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.put("/api/profile", json={
        "interests": ["exams", "schemes"],
        "state": "Maharashtra",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "employed",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["interests"] == ["exams", "schemes"]
    assert data["state"] == "Maharashtra"
    assert data["education_level"] == "graduate"


@pytest.mark.asyncio
async def test_update_profile_partial(client):
    """Test partial profile update."""
    await client.post("/api/auth/register", json={
        "email": "partial@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    # Set initial values
    await client.put("/api/profile", json={
        "interests": ["exams"],
        "state": "Punjab",
        "education_level": "graduate",
    })

    # Update only state
    response = await client.put("/api/profile", json={
        "state": "Delhi",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["state"] == "Delhi"
    assert data["education_level"] == "graduate"  # Preserved


@pytest.mark.asyncio
async def test_profile_validation(client):
    """Test profile field validation."""
    await client.post("/api/auth/register", json={
        "email": "validprofile@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.put("/api/profile", json={
        "education_level": "invalid_level",
    })
    assert response.status_code == 422

    response = await client.put("/api/profile", json={
        "category": "invalid_category",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_profile_unauthenticated(client):
    """Test profile requires authentication."""
    response = await client.get("/api/profile")
    assert response.status_code == 401

    response = await client.put("/api/profile", json={"state": "Delhi"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_profile_completeness(client):
    """Test profile completeness endpoint."""
    await client.post("/api/auth/register", json={
        "email": "complete@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    # Empty profile should have low completeness
    response = await client.get("/api/profile/completeness")
    assert response.status_code == 200
    data = response.json()
    assert "percentage" in data
    assert data["percentage"] < 50

    # Fill profile
    await client.put("/api/profile", json={
        "interests": ["exams"],
        "state": "Punjab",
        "education_level": "graduate",
        "category": "general",
        "employment_status": "employed",
    })

    response = await client.get("/api/profile/completeness")
    data = response.json()
    assert data["percentage"] > 50


@pytest.mark.asyncio
async def test_match_with_saved_profile(client):
    """Test running matching with saved profile."""
    await client.post("/api/auth/register", json={
        "email": "matchprofile@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    await client.put("/api/profile", json={
        "interests": ["exams"],
        "state": "Punjab",
        "education_level": "graduate",
        "date_of_birth": "2000-01-01",
    })

    response = await client.post("/api/profile/match")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert "counts" in data


# ── Password Change ──


@pytest.mark.asyncio
async def test_change_password(client):
    """Test password change."""
    await client.post("/api/auth/register", json={
        "email": "changepw@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.post("/api/profile/change-password", json={
        "current_password": "SecurePass1",
        "new_password": "NewSecurePass2",
        "confirm_password": "NewSecurePass2",
    })
    assert response.status_code == 200

    # Old password should no longer work
    await client.post("/api/auth/logout")
    response = await client.post("/api/auth/login", json={
        "email": "changepw@example.com",
        "password": "SecurePass1",
    })
    assert response.status_code == 401

    # New password should work
    response = await client.post("/api/auth/login", json={
        "email": "changepw@example.com",
        "password": "NewSecurePass2",
    })
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_change_password_wrong_current(client):
    """Test password change with wrong current password."""
    await client.post("/api/auth/register", json={
        "email": "wrongpw@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.post("/api/profile/change-password", json={
        "current_password": "WrongCurrent1",
        "new_password": "NewSecurePass2",
        "confirm_password": "NewSecurePass2",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_change_password_mismatch(client):
    """Test password change with mismatched new passwords."""
    await client.post("/api/auth/register", json={
        "email": "mismatchpw@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.post("/api/profile/change-password", json={
        "current_password": "SecurePass1",
        "new_password": "NewSecurePass2",
        "confirm_password": "DifferentPass2",
    })
    assert response.status_code == 422


# ── Account Deletion ──


@pytest.mark.asyncio
async def test_delete_account(client):
    """Test account deletion."""
    await client.post("/api/auth/register", json={
        "email": "delete@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.delete("/api/profile/account")
    assert response.status_code == 204

    # Account should no longer work
    response = await client.get("/api/auth/me")
    assert response.status_code == 401

    # Re-register should work (email freed)
    response = await client.post("/api/auth/register", json={
        "email": "delete@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_delete_account_with_profile(client):
    """Test account deletion removes profile too."""
    await client.post("/api/auth/register", json={
        "email": "deleteprofile@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    await client.put("/api/profile", json={
        "interests": ["exams"],
        "state": "Punjab",
    })

    response = await client.delete("/api/profile/account")
    assert response.status_code == 204

    # Re-register and check fresh profile
    await client.post("/api/auth/register", json={
        "email": "deleteprofile@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    response = await client.get("/api/profile")
    data = response.json()
    assert data["interests"] == []  # Fresh profile, not old data


# ── Cross-user Security ──


@pytest.mark.asyncio
async def test_users_cannot_access_other_profiles(client):
    """Test that User A cannot access User B's profile."""
    # Create User A
    await client.post("/api/auth/register", json={
        "email": "userA@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    await client.put("/api/profile", json={"state": "Punjab"})
    await client.post("/api/auth/logout")

    # Create User B
    await client.post("/api/auth/register", json={
        "email": "userB@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    # User B should see their own profile, not User A's
    response = await client.get("/api/profile")
    assert response.status_code == 200
    data = response.json()
    assert data["state"] is None  # User B's profile, not Punjab


@pytest.mark.asyncio
async def test_admin_endpoints_not_accessible_to_users(client):
    """Test that admin endpoints are not accessible to public users."""
    await client.post("/api/auth/register", json={
        "email": "normaluser@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    # Try to access admin endpoint — public user token won't be found as admin
    response = await client.get("/api/admin/auth/me")
    assert response.status_code in [401, 403]


# ── Page Routes ──


@pytest.mark.asyncio
async def test_register_page(client):
    """Test register page renders."""
    response = await client.get("/register")
    assert response.status_code == 200
    assert "Create Account" in response.text


@pytest.mark.asyncio
async def test_login_page(client):
    """Test login page renders."""
    response = await client.get("/login")
    assert response.status_code == 200
    assert "Sign In" in response.text


@pytest.mark.asyncio
async def test_dashboard_page(client):
    """Test dashboard page renders."""
    response = await client.get("/dashboard")
    assert response.status_code == 200
    assert "Dashboard" in response.text


@pytest.mark.asyncio
async def test_profile_edit_page(client):
    """Test profile edit page renders."""
    response = await client.get("/profile")
    assert response.status_code == 200
    assert "Edit Profile" in response.text


# ── Security ──


@pytest.mark.asyncio
async def test_password_never_returned(client):
    """Test that password hash is never in any response."""
    response = await client.post("/api/auth/register", json={
        "email": "security@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })
    data = response.json()
    assert "password" not in data
    assert "hashed_password" not in data

    response = await client.get("/api/auth/me")
    data = response.json()
    assert "password" not in data
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_session_cookie_set(client):
    """Test that session cookie is set on login."""
    await client.post("/api/auth/register", json={
        "email": "cookie@example.com",
        "password": "SecurePass1",
        "confirm_password": "SecurePass1",
    })

    response = await client.post("/api/auth/login", json={
        "email": "cookie@example.com",
        "password": "SecurePass1",
    })
    assert response.status_code == 200

    # Check cookies
    cookies = dict(client.cookies)
    assert "svatantra_session" in cookies
