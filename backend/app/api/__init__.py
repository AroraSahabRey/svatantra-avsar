"""
API v1 router aggregation.
"""

from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.opportunities import router as opportunities_router, categories_router
from app.api.v1.matches import router as matches_router
from app.api.v1.search import router as search_router
from app.api.v1.admin_auth import router as admin_auth_router
from app.api.v1.admin import router as admin_router
from app.api.v1.admin_guides import router as admin_guides_router
from app.api.v1.admin_pages import router as admin_pages_router
from app.api.v1.user_auth import router as user_auth_router
from app.api.v1.user_profile import router as user_profile_router
from app.api.v1.user_pages import router as user_pages_router
from app.api.v1.saved_opportunities import router as saved_router
from app.api.v1.diagnostic import router as diagnostic_router  # TODO(TEMPORARY-REMOVE)

api_router = APIRouter()

api_router.include_router(health_router, tags=["health"])
api_router.include_router(opportunities_router, prefix="/opportunities", tags=["opportunities"])
api_router.include_router(categories_router, prefix="/categories", tags=["categories"])
api_router.include_router(matches_router, prefix="/matches", tags=["matches"])
api_router.include_router(search_router, prefix="/search", tags=["search"])

# Public user auth, profile, and saved opportunities
api_router.include_router(user_auth_router, prefix="/auth", tags=["user-auth"])
api_router.include_router(user_profile_router, prefix="/profile", tags=["user-profile"])
api_router.include_router(saved_router, prefix="/saved", tags=["saved-opportunities"])

# Admin routes
api_router.include_router(admin_auth_router, tags=["admin-auth"])
api_router.include_router(admin_router, tags=["admin-opportunities"])
api_router.include_router(admin_guides_router, tags=["admin-guides"])
api_router.include_router(diagnostic_router, tags=["diagnostic"])  # TODO(TEMPORARY-REMOVE)

# Page routes are registered directly in main.py (no /api prefix)
