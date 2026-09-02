"""
स्वतंत्र AVSAR — FastAPI Application
"""

import time
import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.core.config import settings
from app.api import api_router
from app.api.v1.seo import router as seo_router
from app.api.v1.admin_pages import router as admin_pages_router
from app.api.v1.user_pages import router as user_pages_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info("Starting स्वतंत्र AVSAR API...")
    yield
    logger.info("Shutting down स्वतंत्र AVSAR API...")


app = FastAPI(
    title="स्वतंत्र AVSAR API",
    description="API for discovering competitive exams, government schemes, and business opportunities in India.",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add request processing time to response headers."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)

    # Log request
    logger.info(
        f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}"
    )

    return response


# ── Include API routes ──
app.include_router(api_router, prefix="/api")

# ── Include SEO routes (server-rendered pages) ──
app.include_router(seo_router)

# ── Include page routes (server-rendered, no /api prefix) ──
app.include_router(admin_pages_router)
app.include_router(user_pages_router)


# ── Static file serving ──

# Serve frontend static files
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
if os.path.exists(frontend_dir):
    app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend")

# Serve admin static files
admin_static_dir = os.path.join(os.path.dirname(__file__), "templates", "admin", "static")
if os.path.exists(admin_static_dir):
    app.mount("/admin/static", StaticFiles(directory=admin_static_dir), name="admin-static")

# Serve user account static files (user.css, user.js)
user_static_dir = os.path.join(os.path.dirname(__file__), "templates", "static")
if os.path.exists(user_static_dir):
    app.mount("/static", StaticFiles(directory=user_static_dir), name="user-static")


# ── Root redirect ──

@app.get("/api")
async def api_root():
    """API root endpoint."""
    return {
        "name": "स्वतंत्र AVSAR API",
        "version": "0.1.0",
        "docs": "/docs" if settings.ENVIRONMENT == "development" else None,
    }


@app.get("/find-opportunities")
@app.get("/find-opportunities.html")
async def find_opportunities():
    """Serve the onboarding/results page."""
    page_path = os.path.join(frontend_dir, "pages", "find-opportunities.html")
    if os.path.exists(page_path):
        return FileResponse(page_path)
    return {"error": "Page not found"}
