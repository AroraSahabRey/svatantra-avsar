"""
Seed script to import real opportunities from real_data.py into database.

Usage:
    python -m app.utils.seed_real_data
"""

import asyncio
import sys
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory, engine, Base
from app.models import OpportunityCategory, Opportunity, DataImportLog
from app.utils.real_data import REAL_OPPORTUNITIES
from app.services.import_service import (
    import_opportunity,
    validate_opportunity_record,
    ValidationError,
)


async def ensure_categories(db: AsyncSession) -> dict:
    """Ensure categories exist and return mapping."""
    categories = [
        {"name": "Competitive Exams", "slug": "exams", "description": "Government and public-sector competitive examinations", "icon": "📝", "color": "#7c3aed", "sort_order": 1},
        {"name": "Government Schemes", "slug": "schemes", "description": "Central and state government welfare and support programs", "icon": "🏛️", "color": "#0891b2", "sort_order": 2},
        {"name": "Business Opportunities", "slug": "business", "description": "Business opportunities with potential government support", "icon": "💼", "color": "#c2410c", "sort_order": 3},
    ]
    
    category_map = {}
    for cat_data in categories:
        result = await db.execute(
            select(OpportunityCategory).where(OpportunityCategory.slug == cat_data["slug"])
        )
        existing = result.scalar_one_or_none()
        
        if existing:
            category_map[cat_data["slug"]] = existing
        else:
            category = OpportunityCategory(**cat_data)
            db.add(category)
            await db.flush()
            category_map[cat_data["slug"]] = category
    
    await db.commit()
    return category_map


async def import_real_opportunities(dry_run: bool = False):
    """Import real opportunities from real_data.py."""
    print(f"📥 Importing {len(REAL_OPPORTUNITIES)} real opportunities...")
    
    async with async_session_factory() as db:
        # Create tables if needed
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        # Ensure categories exist
        category_map = await ensure_categories(db)
        print(f"✓ Categories ready: {list(category_map.keys())}")
        
        if dry_run:
            print("\n🔍 DRY RUN - Validating records only\n")
        
        # Create import log
        import_batch = f"real_data_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        import_log = DataImportLog(
            import_batch=import_batch,
            import_type="json",
            started_at=datetime.utcnow(),
            status="running",
            total_records=len(REAL_OPPORTUNITIES),
        )
        db.add(import_log)
        await db.flush()
        
        successful = 0
        failed = 0
        skipped = 0
        errors = []
        
        for i, record in enumerate(REAL_OPPORTUNITIES):
            try:
                # Validate
                validation_errors = validate_opportunity_record(record)
                if validation_errors:
                    print(f"  ❌ [{i+1}] {record.get('name', 'Unknown')}: {', '.join(validation_errors)}")
                    failed += 1
                    errors.append({
                        "record": i,
                        "name": record.get("name", "Unknown"),
                        "errors": validation_errors,
                    })
                    continue
                
                if dry_run:
                    print(f"  ✓ [{i+1}] {record.get('name', 'Unknown')}")
                    successful += 1
                    continue
                
                # Import
                opportunity, warnings = await import_opportunity(
                    db, record, import_batch, skip_duplicates=True
                )
                
                if opportunity:
                    print(f"  ✓ [{i+1}] {opportunity.name}")
                    successful += 1
                    if warnings:
                        for w in warnings:
                            print(f"    ⚠️  {w}")
                else:
                    print(f"  ⏭️  [{i+1}] {record.get('name', 'Unknown')} (skipped - duplicate)")
                    skipped += 1
                    if warnings:
                        for w in warnings:
                            print(f"    ⚠️  {w}")
                    
            except ValidationError as e:
                print(f"  ❌ [{i+1}] {record.get('name', 'Unknown')}: {e}")
                failed += 1
                errors.append({
                    "record": i,
                    "name": record.get("name", "Unknown"),
                    "errors": e.errors,
                })
            except Exception as e:
                print(f"  ❌ [{i+1}] {record.get('name', 'Unknown')}: {str(e)}")
                failed += 1
                errors.append({
                    "record": i,
                    "name": record.get("name", "Unknown"),
                    "errors": [str(e)],
                })
        
        # Update import log
        import_log.completed_at = datetime.utcnow()
        import_log.status = "completed" if not errors else "completed_with_errors"
        import_log.successful_records = successful
        import_log.failed_records = failed
        import_log.error_details = errors if errors else None
        
        await db.commit()
        
        # Summary
        print(f"\n{'='*60}")
        print(f"📊 Import Summary")
        print(f"{'='*60}")
        print(f"  Total:      {len(REAL_OPPORTUNITIES)}")
        print(f"  Successful: {successful}")
        print(f"  Skipped:    {skipped}")
        print(f"  Failed:     {failed}")
        print(f"  Batch ID:   {import_batch}")
        print(f"{'='*60}")
        
        if dry_run:
            print("\n🔍 Dry run complete. No data was imported.")
        
        return {
            "total": len(REAL_OPPORTUNITIES),
            "successful": successful,
            "skipped": skipped,
            "failed": failed,
            "errors": errors,
            "batch": import_batch,
        }


async def main():
    """Main entry point."""
    dry_run = "--dry-run" in sys.argv
    await import_real_opportunities(dry_run=dry_run)


if __name__ == "__main__":
    asyncio.run(main())
