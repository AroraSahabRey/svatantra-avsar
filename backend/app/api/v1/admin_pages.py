"""
Admin server-rendered pages — dashboard, opportunity management, guides, reviews.
"""

import os
from datetime import datetime

from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.core.auth import get_current_admin
from app.core.database import get_db
from app.models import AdminUser

templates_dir = os.path.join(os.path.dirname(__file__), "..", "..", "templates", "admin")
templates = Jinja2Templates(directory=templates_dir)

router = APIRouter(tags=["admin-pages"])


def format_datetime(dt):
    if not dt:
        return ""
    if isinstance(dt, str):
        return dt
    return dt.strftime("%Y-%m-%d %H:%M")


def format_date(d):
    if not d:
        return ""
    if isinstance(d, str):
        return d
    return d.strftime("%Y-%m-%d")


# Make filters available to all templates
templates.env.filters["format_datetime"] = format_datetime
templates.env.filters["format_date"] = format_date


@router.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Admin dashboard — requires client-side auth check."""
    return templates.TemplateResponse("dashboard.html", {"request": request})


@router.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    """Admin login page."""
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/admin/opportunities", response_class=HTMLResponse)
async def admin_opportunities_page(request: Request):
    """Opportunity management page."""
    return templates.TemplateResponse("opportunities.html", {"request": request})


@router.get("/admin/opportunities/{opp_id}", response_class=HTMLResponse)
async def admin_opportunity_detail_page(request: Request, opp_id: str):
    """Opportunity detail/edit page."""
    return templates.TemplateResponse("opportunity_edit.html", {"request": request, "opp_id": opp_id})


@router.get("/admin/opportunities/new", response_class=HTMLResponse)
async def admin_opportunity_new_page(request: Request):
    """Create new opportunity page."""
    return templates.TemplateResponse("opportunity_edit.html", {"request": request, "opp_id": None})


@router.get("/admin/guides", response_class=HTMLResponse)
async def admin_guides_page(request: Request):
    """Guide management page."""
    return templates.TemplateResponse("guides.html", {"request": request})


@router.get("/admin/reviews", response_class=HTMLResponse)
async def admin_reviews_page(request: Request):
    """Review queue page."""
    return templates.TemplateResponse("reviews.html", {"request": request})


@router.get("/admin/audit", response_class=HTMLResponse)
async def admin_audit_page(request: Request):
    """Audit log page."""
    return templates.TemplateResponse("audit.html", {"request": request})
