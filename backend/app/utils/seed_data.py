"""
Seed demo data for the स्वतंत्र AVSAR platform.
"""

import asyncio
import uuid
from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory, Base, engine
from app.models import (
    OpportunityCategory,
    Opportunity,
    EligibilityRule,
    EligibilityCondition,
    OfficialSource,
)


async def seed_categories(db: AsyncSession) -> dict:
    """Seed opportunity categories."""
    categories = [
        {
            "name": "Competitive Exams",
            "slug": "exams",
            "description": "Government and public-sector competitive examinations",
            "icon": "📝",
            "color": "#7c3aed",
            "sort_order": 1,
        },
        {
            "name": "Government Schemes",
            "slug": "schemes",
            "description": "Central and state government welfare and support programs",
            "icon": "🏛️",
            "color": "#0891b2",
            "sort_order": 2,
        },
        {
            "name": "Business Opportunities",
            "slug": "business",
            "description": "Business opportunities with potential government support",
            "icon": "💼",
            "color": "#c2410c",
            "sort_order": 3,
        },
    ]
    
    category_map = {}
    for cat_data in categories:
        # Check if exists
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


async def seed_opportunities(db: AsyncSession, category_map: dict):
    """Seed demo opportunities."""
    opportunities = [
        # ── Exams ──
        {
            "category_slug": "exams",
            "name": "SSC Combined Graduate Level Examination",
            "slug": "ssc-cgl-demo",
            "description": "National-level examination for recruitment to Group B and Group C posts in government ministries.",
            "full_description": "The SSC CGL examination is conducted by the Staff Selection Commission for recruitment to various Group B and Group C posts in government ministries, departments, and organizations.",
            "type": "competitive_exam",
            "scope": "national",
            "state_availability": None,  # All states
            "target_beneficiaries": "Graduates seeking government employment",
            "application_process": "Apply online through SSC website",
            "application_url": "https://ssc.nic.in",
            "application_closing_date": date(2026, 4, 15),
            "status": "active",
            "source_organization": "Staff Selection Commission",
            "official_website_url": "https://ssc.nic.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["ssc", "graduate", "government", "exam"],
            "rules": [
                {
                    "description": "Age and education requirements",
                    "logic": "AND",
                    "conditions": [
                        {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                        {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                        {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate", "doctorate"], "value_type": "list"},
                    ],
                }
            ],
        },
        {
            "category_slug": "exams",
            "name": "IBPS Probationary Officer",
            "slug": "ibps-po-demo",
            "description": "Recruitment of Probationary Officers in participating public sector banks across India.",
            "full_description": "IBPS PO examination is conducted for recruitment of Probationary Officers in participating public sector banks.",
            "type": "competitive_exam",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "Graduates seeking banking careers",
            "application_process": "Apply online through IBPS website",
            "application_url": "https://ibps.in",
            "status": "active",
            "source_organization": "Institute of Banking Personnel Selection",
            "official_website_url": "https://ibps.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["ibps", "banking", "graduate", "exam"],
            "rules": [
                {
                    "description": "Age and education requirements",
                    "logic": "AND",
                    "conditions": [
                        {"field": "age", "operator": "gte", "value": 20, "value_type": "number"},
                        {"field": "age", "operator": "lte", "value": 30, "value_type": "number"},
                        {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate"], "value_type": "list"},
                    ],
                }
            ],
        },
        {
            "category_slug": "exams",
            "name": "UPSC Civil Services Examination",
            "slug": "upsc-cse-demo",
            "description": "Premier examination for recruitment to Indian Administrative Service and other civil services.",
            "full_description": "The UPSC Civil Services Examination is conducted for recruitment to Indian Administrative Service (IAS), Indian Foreign Service (IFS), Indian Police Service (IPS), and other Group A services.",
            "type": "competitive_exam",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "Graduates seeking civil services careers",
            "application_process": "Apply online through UPSC website",
            "application_url": "https://upsc.gov.in",
            "status": "upcoming",
            "source_organization": "Union Public Service Commission",
            "official_website_url": "https://upsc.gov.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["upsc", "civil-services", "graduate", "exam"],
            "rules": [
                {
                    "description": "Age and education requirements",
                    "logic": "AND",
                    "conditions": [
                        {"field": "age", "operator": "gte", "value": 21, "value_type": "number"},
                        {"field": "age", "operator": "lte", "value": 32, "value_type": "number"},
                        {"field": "education_level", "operator": "in", "value": ["graduate", "postgraduate", "doctorate"], "value_type": "list"},
                    ],
                }
            ],
        },
        # ── Schemes ──
        {
            "category_slug": "schemes",
            "name": "PM-KISAN Samman Nidhi",
            "slug": "pm-kisan-demo",
            "description": "Income support scheme providing financial benefit to landholding farmer households.",
            "full_description": "PM-KISAN provides income support of ₹6,000 per year to landholding farmer families through three equal instalments.",
            "type": "income_support",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "Landholding farmer families",
            "benefits": "₹6,000 per year in three instalments",
            "application_process": "Apply through PM-KISAN portal or CSC",
            "application_url": "https://pmkisan.gov.in",
            "status": "active",
            "source_organization": "Ministry of Agriculture",
            "official_website_url": "https://pmkisan.gov.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["pm-kisan", "farmer", "income-support"],
            "rules": [
                {
                    "description": "Must be a farmer with land",
                    "logic": "AND",
                    "conditions": [
                        {"field": "has_business", "operator": "eq", "value": True, "value_type": "boolean"},
                    ],
                }
            ],
        },
        {
            "category_slug": "schemes",
            "name": "Pradhan Mantri Mudra Yojana",
            "slug": "pmmj-demo",
            "description": "Provides loans up to ₹10 lakh to non-corporate, non-farm small/micro enterprises.",
            "full_description": "PMMY provides loans to non-corporate, non-farm small/micro enterprises for income generating activities.",
            "type": "loan_scheme",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "Small business owners and entrepreneurs",
            "benefits": "Loans up to ₹10 lakh without collateral",
            "application_process": "Apply through participating banks or NBFCs",
            "status": "active",
            "source_organization": "Ministry of Finance",
            "official_website_url": "https://mudra.org.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["mudra", "loan", "business", "entrepreneur"],
            "rules": [
                {
                    "description": "Age requirement",
                    "logic": "AND",
                    "conditions": [
                        {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                    ],
                }
            ],
        },
        {
            "category_slug": "schemes",
            "name": "Stand-Up India Scheme",
            "slug": "standup-india-demo",
            "description": "Bank loans between ₹10 lakh and ₹1 crore for SC/ST or women entrepreneurs.",
            "full_description": "Stand-Up India provides bank loans between ₹10 lakh and ₹1 crore for greenfield enterprises in manufacturing, services, or trading.",
            "type": "loan_scheme",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "SC/ST or women entrepreneurs",
            "benefits": "Loans between ₹10 lakh and ₹1 crore",
            "application_process": "Apply through scheduled banks",
            "status": "active",
            "source_organization": "Ministry of Finance",
            "official_website_url": "https://www.standupmitra.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["stand-up-india", "sc-st", "women", "loan", "business"],
            "rules": [
                {
                    "description": "Must be SC/ST or women entrepreneur",
                    "logic": "OR",
                    "conditions": [
                        {"field": "category", "operator": "in", "value": ["sc", "st"], "value_type": "list"},
                    ],
                }
            ],
        },
        # ── Business ──
        {
            "category_slug": "business",
            "name": "Food Processing Business",
            "slug": "food-processing-demo",
            "description": "Small-scale food processing unit with potential government scheme connections.",
            "full_description": "Food processing business opportunity with connections to PMFME scheme and state-level support programs.",
            "type": "business_opportunity",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "Aspiring food entrepreneurs",
            "benefits": "Potential access to PMFME scheme and state subsidies",
            "application_process": "Register business and apply for relevant schemes",
            "status": "active",
            "source_organization": "Ministry of Food Processing Industries",
            "official_website_url": "https://mofpi.gov.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["food-processing", "business", "agriculture", "pmfme"],
            "rules": [
                {
                    "description": "Age and interest requirement",
                    "logic": "AND",
                    "conditions": [
                        {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                        {"field": "interests", "operator": "contains", "value": "business", "value_type": "string"},
                    ],
                }
            ],
        },
        {
            "category_slug": "business",
            "name": "Retail Trading Business",
            "slug": "retail-trading-demo",
            "description": "Retail trading business with potential state entrepreneurship scheme connections.",
            "full_description": "Retail trading opportunity with connections to state-level entrepreneurship support and bank financing.",
            "type": "business_opportunity",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "Aspiring retail entrepreneurs",
            "benefits": "Potential access to state schemes and bank financing",
            "application_process": "Register business and explore financing options",
            "status": "active",
            "source_organization": "State Industries Department",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["retail", "trading", "business", "entrepreneurship"],
            "rules": [
                {
                    "description": "Age and interest requirement",
                    "logic": "AND",
                    "conditions": [
                        {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                        {"field": "interests", "operator": "contains", "value": "business", "value_type": "string"},
                    ],
                }
            ],
        },
        {
            "category_slug": "business",
            "name": "Technology Startup",
            "slug": "tech-startup-demo",
            "description": "Technology business with potential Startup India initiative connections.",
            "full_description": "Technology startup opportunity with connections to Startup India initiative and state innovation programs.",
            "type": "business_opportunity",
            "scope": "national",
            "state_availability": None,
            "target_beneficiaries": "Tech entrepreneurs",
            "benefits": "Potential Startup India recognition and benefits",
            "application_process": "Register startup and apply for DPIIT recognition",
            "status": "active",
            "source_organization": "Department for Promotion of Industry and Internal Trade",
            "official_website_url": "https://www.startupindia.gov.in",
            "is_demo": True,
            "verification_status": "unverified",
            "tags": ["startup", "technology", "business", "startup-india"],
            "rules": [
                {
                    "description": "Age and interest requirement",
                    "logic": "AND",
                    "conditions": [
                        {"field": "age", "operator": "gte", "value": 18, "value_type": "number"},
                        {"field": "interests", "operator": "contains", "value": "business", "value_type": "string"},
                    ],
                }
            ],
        },
    ]
    
    for opp_data in opportunities:
        # Check if exists
        result = await db.execute(
            select(Opportunity).where(Opportunity.slug == opp_data["slug"])
        )
        existing = result.scalar_one_or_none()
        
        if existing:
            continue
        
        # Get category
        category = category_map.get(opp_data.pop("category_slug"))
        if not category:
            continue
        
        # Extract rules
        rules_data = opp_data.pop("rules", [])
        
        # Create opportunity
        opportunity = Opportunity(**opp_data, category_id=category.id)
        db.add(opportunity)
        await db.flush()
        
        # Create rules and conditions
        for rule_data in rules_data:
            conditions_data = rule_data.pop("conditions", [])
            rule = EligibilityRule(
                opportunity_id=opportunity.id,
                **rule_data,
            )
            db.add(rule)
            await db.flush()
            
            for i, cond_data in enumerate(conditions_data):
                condition = EligibilityCondition(
                    rule_id=rule.id,
                    sort_order=i,
                    **cond_data,
                )
                db.add(condition)
        
        # Add demo official source
        if opp_data.get("official_website_url"):
            source = OfficialSource(
                opportunity_id=opportunity.id,
                label="Official Website",
                url=opp_data["official_website_url"],
                type="website",
                is_primary=True,
            )
            db.add(source)
    
    await db.commit()


async def seed():
    """Run all seed operations."""
    async with async_session_factory() as db:
        # Create tables (for development - in production use Alembic)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        # Seed data
        category_map = await seed_categories(db)
        await seed_opportunities(db, category_map)
        
        print("✓ Seed data inserted successfully")


if __name__ == "__main__":
    asyncio.run(seed())
