"""
Seed script for creating the initial admin user.

Usage:
    python -m app.utils.seed_admin

Environment variables:
    ADMIN_USERNAME - Admin username (default: admin)
    ADMIN_EMAIL - Admin email (default: admin@indiaopportunityengine.in)
    ADMIN_PASSWORD - Admin password (required)
    ADMIN_FULL_NAME - Admin full name (default: Site Admin)
"""

import asyncio
import os
import sys
import uuid

from sqlalchemy import select

from app.core.database import async_session_factory
from app.core.auth import hash_password
from app.models import AdminUser


async def create_admin():
    username = os.environ.get("ADMIN_USERNAME", "admin")
    email = os.environ.get("ADMIN_EMAIL", "admin@indiaopportunityengine.in")
    password = os.environ.get("ADMIN_PASSWORD")
    full_name = os.environ.get("ADMIN_FULL_NAME", "Site Admin")
    role = os.environ.get("ADMIN_ROLE", "admin")

    if not password:
        print("ERROR: ADMIN_PASSWORD environment variable is required.")
        print("Usage: ADMIN_PASSWORD=yourpassword python -m app.utils.seed_admin")
        sys.exit(1)

    async with async_session_factory() as db:
        # Check if admin already exists
        result = await db.execute(
            select(AdminUser).where(AdminUser.username == username)
        )
        existing = result.scalar_one_or_none()
        if existing:
            print(f"Admin user '{username}' already exists. Updating password...")
            existing.hashed_password = hash_password(password)
            existing.email = email
            existing.full_name = full_name
            existing.role = role
            existing.is_active = True
            await db.commit()
            print(f"Admin user '{username}' updated successfully.")
            return

        # Create new admin
        admin = AdminUser(
            id=uuid.uuid4(),
            username=username,
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            role=role,
            is_active=True,
        )
        db.add(admin)
        await db.commit()
        print(f"Admin user '{username}' created successfully with role '{role}'.")


if __name__ == "__main__":
    asyncio.run(create_admin())
