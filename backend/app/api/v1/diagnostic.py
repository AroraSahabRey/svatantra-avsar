"""
TODO(TEMPORARY-REMOVE): Read-only diagnostic endpoint for production DB inspection.
Remove this entire file after diagnostics are complete.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import require_role, ROLE_ADMIN
from app.core.database import get_db, Base

router = APIRouter(tags=["diagnostic"])


@router.get("/admin/diagnostic/db-state")
async def diagnostic_db_state(
    _admin=Depends(require_role(ROLE_ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    """
    TODO(TEMPORARY-REMOVE): Read-only production database diagnostic.
    Returns schema inspection results only. No mutations.
    Remove after diagnosing the missing 'opportunities' table.
    """

    # 1. Check if alembic_version table exists
    r = await db.execute(text(
        "SELECT EXISTS ("
        "  SELECT 1 FROM information_schema.tables"
        "  WHERE table_schema = 'public' AND table_name = 'alembic_version'"
        ")"
    ))
    has_alembic_version = r.scalar()

    # 2. Alembic version(s) recorded
    alembic_versions = []
    if has_alembic_version:
        r = await db.execute(text("SELECT version_num FROM alembic_version"))
        alembic_versions = [row[0] for row in r.fetchall()]

    # 3. All public tables
    r = await db.execute(text(
        "SELECT table_name FROM information_schema.tables"
        " WHERE table_schema = 'public' ORDER BY table_name"
    ))
    public_tables = [row[0] for row in r.fetchall()]

    # 4. current_database(), current_schema(), current_schemas(true)
    r = await db.execute(text(
        "SELECT current_database(), current_schema(), current_schemas(true)"
    ))
    row = r.fetchone()
    current_database = row[0]
    current_schema = row[1]
    all_schemas = row[2]

    # 5. Whether 'opportunities' exists in Base.metadata
    opportunities_in_metadata = "opportunities" in Base.metadata.tables

    return {
        "TODO_REMOVE": "TEMPORARY DIAGNOSTIC — REMOVE AFTER INVESTIGATION",
        "alembic_version_table_exists": has_alembic_version,
        "alembic_versions": alembic_versions,
        "public_tables": public_tables,
        "public_table_count": len(public_tables),
        "current_database": current_database,
        "current_schema": current_schema,
        "all_schemas": all_schemas,
        "opportunities_in_metadata": opportunities_in_metadata,
        "expected_core_tables": {
            "001_initial": [
                "opportunities", "opportunity_categories", "opportunity_types",
                "life_stages", "education_levels", "verification_statuses",
            ],
            "002_phase6": [
                "source_snapshots", "opportunity_versions", "opportunity_reviews",
                "source_registry", "data_import_logs",
            ],
            "003_phase9a": ["admin_users", "audit_logs"],
            "004_phase9b": ["users", "user_profiles"],
            "005": ["saved_opportunities"],
        },
    }
