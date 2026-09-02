"""
Content Audit — Production readiness report for all content and data.

Usage:
    python -m app.utils.content_audit

Produces a comprehensive audit of all opportunities, guides, and SEO pages.
"""

import sys
import os
import re
from datetime import date, datetime
from typing import Dict, List, Tuple
from collections import Counter
from urllib.parse import urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.utils.real_data import REAL_OPPORTUNITIES
from app.utils.seed_guides import INITIAL_GUIDES
from app.utils.seo import generate_slug, SITE_URL


# ── URL Validation ──

def validate_url(url: str) -> Tuple[bool, str]:
    """Basic URL validation. Returns (is_valid, reason)."""
    if not url:
        return False, "empty"
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False, "missing protocol"
    if "." not in parsed.netloc:
        return False, "no domain"
    if " " in url:
        return False, "contains space"
    return True, "ok"


def check_government_domain(url: str) -> Tuple[bool, str]:
    """Check if URL appears to be a government domain."""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    if domain.endswith(".gov.in") or domain.endswith(".nic.in"):
        return True, "gov.in/nic.in"
    if domain in ("upsc.gov.in", "ssc.nic.in", "ibps.in"):
        return True, "known gov domain"
    return False, "not obviously government"


# ── Opportunity Audit ──

REQUIRED_FIELDS = ["name", "category", "description", "source_organization", "official_website_url"]
IMPORTANT_FIELDS = ["application_url", "benefits", "target_beneficiaries", "tags"]
DATE_FIELDS = ["application_opening_date", "application_closing_date", "exam_date"]


def audit_opportunity(opp: Dict) -> Dict:
    """Audit a single opportunity for production readiness."""
    issues = []
    field_status = {}
    name = opp.get("name", "Unknown")

    # Required fields
    for field in REQUIRED_FIELDS:
        value = opp.get(field)
        if not value:
            issues.append({"severity": "CRITICAL", "field": field, "message": f"Missing required field: {field}"})
            field_status[field] = "MISSING"
        elif isinstance(value, str) and len(value.strip()) == 0:
            issues.append({"severity": "CRITICAL", "field": field, "message": f"Empty required field: {field}"})
            field_status[field] = "MISSING"
        else:
            field_status[field] = "VALID"

    # Important fields
    for field in IMPORTANT_FIELDS:
        value = opp.get(field)
        if not value:
            issues.append({"severity": "WARNING", "field": field, "message": f"Missing important field: {field}"})
            field_status[field] = "MISSING"
        else:
            field_status[field] = "VALID"

    # Official URL validation
    official_url = opp.get("official_website_url", "")
    if official_url:
        valid, reason = validate_url(official_url)
        if not valid:
            issues.append({"severity": "CRITICAL", "field": "official_website_url", "message": f"Invalid URL ({reason}): {official_url}"})
            field_status["official_website_url"] = "QUESTIONABLE"
        else:
            is_gov, gov_reason = check_government_domain(official_url)
            if not is_gov and not official_url.startswith("http"):
                pass  # Already caught above
            field_status["official_website_url"] = "VALID"

    # Application URL validation
    app_url = opp.get("application_url", "")
    if app_url:
        valid, reason = validate_url(app_url)
        if not valid:
            issues.append({"severity": "WARNING", "field": "application_url", "message": f"Invalid application URL ({reason}): {app_url}"})
            field_status["application_url"] = "QUESTIONABLE"

    # Date validation
    for field in DATE_FIELDS:
        value = opp.get(field)
        if value:
            try:
                if isinstance(value, str):
                    date.fromisoformat(value)
                field_status[field] = "VALID"
            except (ValueError, TypeError):
                issues.append({"severity": "WARNING", "field": field, "message": f"Invalid date format: {value}"})
                field_status[field] = "QUESTIONABLE"
        else:
            field_status[field] = "MISSING"

    # Description quality
    desc = opp.get("description", "")
    if desc and len(desc) < 30:
        issues.append({"severity": "INFO", "field": "description", "message": f"Description very short ({len(desc)} chars)"})

    # Benefits check
    benefits = opp.get("benefits", "")
    if benefits:
        # Check for non-ASCII characters (potential encoding issues)
        non_ascii = [c for c in benefits if ord(c) > 127 and c not in "₹,." ]
        if non_ascii:
            issues.append({"severity": "WARNING", "field": "benefits", "message": f"Non-ASCII characters in benefits: {''.join(non_ascii[:5])}"})
            field_status["benefits"] = "QUESTIONABLE"

    # Official sources check
    sources = opp.get("official_sources", [])
    if not sources:
        issues.append({"severity": "WARNING", "field": "official_sources", "message": "No official sources listed"})
        field_status["official_sources"] = "MISSING"
    elif not any(s.get("is_primary") for s in sources):
        issues.append({"severity": "INFO", "field": "official_sources", "message": "No primary source marked"})

    # Category-specific checks
    category = opp.get("category", "")
    if category == "exams":
        if opp.get("min_age") is None and opp.get("max_age") is None:
            issues.append({"severity": "INFO", "field": "age_range", "message": "No age requirements defined"})
        if not opp.get("education_levels"):
            issues.append({"severity": "WARNING", "field": "education_levels", "message": "No education levels defined"})
            field_status["education_levels"] = "MISSING"

    # Slug check
    slug = generate_slug(name)
    if len(slug) > 75:
        issues.append({"severity": "INFO", "field": "slug", "message": f"Slug very long ({len(slug)} chars)"})

    # Determine production readiness
    critical = sum(1 for i in issues if i["severity"] == "CRITICAL")
    warnings = sum(1 for i in issues if i["severity"] == "WARNING")

    if critical > 0:
        readiness = "NOT_READY"
    elif warnings > 2:
        readiness = "NEEDS_REVIEW"
    else:
        readiness = "READY"

    return {
        "name": name,
        "category": opp.get("category", ""),
        "slug": slug,
        "readiness": readiness,
        "issues": issues,
        "field_status": field_status,
        "critical_count": critical,
        "warning_count": warnings,
    }


# ── Guide Audit ──

def audit_guide(guide: Dict) -> Dict:
    """Audit a single guide for production readiness."""
    issues = []
    title = guide.get("title", "Unknown")

    # Required fields
    for field in ["slug", "title", "description", "content"]:
        if not guide.get(field):
            issues.append({"severity": "CRITICAL", "field": field, "message": f"Missing {field}"})

    # Content quality
    content = guide.get("content", "")
    if content:
        # Check for headings
        if "<h2" not in content and "<h3" not in content:
            issues.append({"severity": "WARNING", "field": "content", "message": "No subheadings in content"})

        # Check for links
        if "href=" not in content:
            issues.append({"severity": "INFO", "field": "content", "message": "No internal links in content"})

        # Check for disclaimer
        if "disclaimer" not in content.lower() and "verify" not in content.lower():
            issues.append({"severity": "INFO", "field": "content", "message": "No disclaimer or verification note"})

        # Check for matching CTA
        if "find-opportunities" not in content and "eligibility" not in content.lower():
            issues.append({"severity": "INFO", "field": "content", "message": "No matching tool CTA"})

    # SEO fields
    if not guide.get("seo_title"):
        issues.append({"severity": "INFO", "field": "seo_title", "message": "Missing SEO title"})
    if not guide.get("seo_description"):
        issues.append({"severity": "INFO", "field": "seo_description", "message": "Missing SEO description"})

    # Slug check
    slug = guide.get("slug", "")
    if slug and len(slug) > 75:
        issues.append({"severity": "INFO", "field": "slug", "message": f"Slug very long ({len(slug)} chars)"})

    critical = sum(1 for i in issues if i["severity"] == "CRITICAL")
    warnings = sum(1 for i in issues if i["severity"] == "WARNING")

    return {
        "title": title,
        "slug": slug,
        "readiness": "NOT_READY" if critical > 0 else ("NEEDS_REVIEW" if warnings > 1 else "READY"),
        "issues": issues,
        "critical_count": critical,
        "warning_count": warnings,
    }


# ── Internal Link Audit ──

def audit_internal_links() -> Dict:
    """Audit internal links across guides."""
    issues = []
    all_slugs = set()

    # Collect all known slugs
    for opp in REAL_OPPORTUNITIES:
        all_slugs.add(generate_slug(opp.get("name", "")))
    for guide in INITIAL_GUIDES:
        all_slugs.add(guide.get("slug", ""))

    # Check guide content for broken links
    for guide in INITIAL_GUIDES:
        content = guide.get("content", "")
        opp_links = re.findall(r'href="/opportunities/([^"]+)"', content)
        for link_slug in opp_links:
            if link_slug not in all_slugs:
                issues.append({
                    "severity": "WARNING",
                    "source": guide.get("title", ""),
                    "message": f"Broken link: /opportunities/{link_slug}",
                })

    # Check for orphan opportunities (not linked from any guide)
    linked_opps = set()
    for guide in INITIAL_GUIDES:
        content = guide.get("content", "")
        opp_links = re.findall(r'href="/opportunities/([^"]+)"', content)
        linked_opps.update(opp_links)

    orphans = [s for s in all_slugs if s not in linked_opps and s not in [g.get("slug") for g in INITIAL_GUIDES]]

    return {
        "total_links_checked": sum(
            len(g.get("content", "").split("/opportunities/")) - 1
            for g in INITIAL_GUIDES
        ),
        "broken_links": [i for i in issues if "Broken" in i["message"]],
        "orphan_count": len(orphans),
        "issues": issues,
    }


# ── Sitemap Audit ──

def audit_sitemap() -> Dict:
    """Audit sitemap for production readiness."""
    issues = []

    # Check for demo opportunities that shouldn't be in sitemap
    demo_opps = [o for o in REAL_OPPORTUNITIES if o.get("is_demo")]
    if demo_opps:
        issues.append({
            "severity": "WARNING",
            "message": f"{len(demo_opps)} demo opportunities found in real data",
        })

    # Check for opportunities without slugs
    no_slug = [o for o in REAL_OPPORTUNITIES if not generate_slug(o.get("name", ""))]
    if no_slug:
        issues.append({
            "severity": "CRITICAL",
            "message": f"{len(no_slug)} opportunities without valid slugs",
        })

    return {
        "total_opportunities": len(REAL_OPPORTUNITIES),
        "issues": issues,
    }


# ── Demo Data Safety ──

def audit_demo_safety() -> Dict:
    """Check that demo data is properly separated."""
    issues = []

    # Check if any opportunities are marked as demo
    demo_count = sum(1 for o in REAL_OPPORTUNITIES if o.get("is_demo"))
    if demo_count > 0:
        issues.append({
            "severity": "INFO",
            "message": f"{demo_count} opportunities marked as demo in real data",
        })

    # All opportunities in REAL_OPPORTUNITIES should be treated as real
    # Check for any that might be demo
    for opp in REAL_OPPORTUNITIES:
        if opp.get("is_demo"):
            issues.append({
                "severity": "WARNING",
                "message": f"Demo opportunity in real data: {opp.get('name', 'Unknown')}",
            })

    return {
        "total": len(REAL_OPPORTUNITIES),
        "demo_count": demo_count,
        "issues": issues,
    }


# ── Main Report ──

def generate_report() -> Dict:
    """Generate full content audit report."""
    # Audit opportunities
    opp_audits = [audit_opportunity(o) for o in REAL_OPPORTUNITIES]
    opp_ready = sum(1 for a in opp_audits if a["readiness"] == "READY")
    opp_needs_review = sum(1 for a in opp_audits if a["readiness"] == "NEEDS_REVIEW")
    opp_not_ready = sum(1 for a in opp_audits if a["readiness"] == "NOT_READY")

    # Audit guides
    guide_audits = [audit_guide(g) for g in INITIAL_GUIDES]
    guide_ready = sum(1 for a in guide_audits if a["readiness"] == "READY")

    # Audit links
    link_audit = audit_internal_links()

    # Audit sitemap
    sitemap_audit = audit_sitemap()

    # Audit demo safety
    demo_audit = audit_demo_safety()

    # Count issues by type
    all_opp_issues = []
    for audit in opp_audits:
        all_opp_issues.extend(audit["issues"])

    all_guide_issues = []
    for audit in guide_audits:
        all_guide_issues.extend(audit["issues"])

    critical = sum(1 for i in all_opp_issues if i["severity"] == "CRITICAL")
    warnings = sum(1 for i in all_opp_issues if i["severity"] == "WARNING")
    infos = sum(1 for i in all_opp_issues if i["severity"] == "INFO")

    guide_critical = sum(1 for i in all_guide_issues if i["severity"] == "CRITICAL")
    guide_warnings = sum(1 for i in all_guide_issues if i["severity"] == "WARNING")

    # Missing fields summary
    missing_fields = Counter()
    for audit in opp_audits:
        for field, status in audit["field_status"].items():
            if status == "MISSING":
                missing_fields[field] += 1

    # URL issues
    url_issues = [i for i in all_opp_issues if "URL" in i.get("field", "") or "url" in i.get("field", "")]

    # Calculate score
    # Weight: critical=15, warnings=2, info=0.5, guide_critical=10, guide_warnings=2
    total_weighted = (critical * 15) + (warnings * 2) + (infos * 0.5) + (guide_critical * 10) + (guide_warnings * 2)
    # Max possible weighted issues for 34 opps + 5 guides is roughly:
    # 34 opps * 5 important fields = 170 warnings max
    # Score: 100 - (total_weighted / max_possible * 100), clamped to 0-100
    max_possible = 200  # Reasonable ceiling
    score = max(0, min(100, 100 - int(total_weighted / max_possible * 100)))

    return {
        "opportunities": {
            "total": len(REAL_OPPORTUNITIES),
            "ready": opp_ready,
            "needs_review": opp_needs_review,
            "not_ready": opp_not_ready,
            "by_category": {
                "exams": sum(1 for o in REAL_OPPORTUNITIES if o.get("category") == "exams"),
                "schemes": sum(1 for o in REAL_OPPORTUNITIES if o.get("category") == "schemes"),
                "business": sum(1 for o in REAL_OPPORTUNITIES if o.get("category") == "business"),
            },
        },
        "guides": {
            "total": len(INITIAL_GUIDES),
            "ready": guide_ready,
            "issues": all_guide_issues,
        },
        "issues": {
            "critical": critical,
            "warnings": warnings,
            "info": infos,
            "guide_critical": guide_critical,
            "guide_warnings": guide_warnings,
        },
        "missing_fields": dict(missing_fields.most_common()),
        "url_issues": url_issues,
        "link_audit": link_audit,
        "sitemap_audit": sitemap_audit,
        "demo_audit": demo_audit,
        "opp_audits": opp_audits,
        "guide_audits": guide_audits,
        "score": score,
    }


def print_report(report: Dict):
    """Pretty-print the content audit report."""
    print("=" * 60)
    print("  CONTENT AUDIT REPORT — PRODUCTION READINESS")
    print("=" * 60)
    print()

    print(f"Content Quality Score: {report['score']}/100")
    print()

    # Opportunities
    opp = report["opportunities"]
    print(f"OPPORTUNITIES: {opp['total']}")
    print(f"  READY: {opp['ready']}")
    print(f"  NEEDS_REVIEW: {opp['needs_review']}")
    print(f"  NOT_READY: {opp['not_ready']}")
    print(f"  By category: {opp['by_category']}")
    print()

    # Issues
    issues = report["issues"]
    print(f"ISSUES:")
    print(f"  Critical: {issues['critical']}")
    print(f"  Warnings: {issues['warnings']}")
    print(f"  Info: {issues['info']}")
    print(f"  Guide critical: {issues['guide_critical']}")
    print(f"  Guide warnings: {issues['guide_warnings']}")
    print()

    # Missing fields
    if report["missing_fields"]:
        print("MISSING FIELDS:")
        for field, count in report["missing_fields"].items():
            print(f"  {field}: {count} opportunities")
        print()

    # URL issues
    if report["url_issues"]:
        print("URL ISSUES:")
        for issue in report["url_issues"]:
            print(f"  [{issue['severity']}] {issue['message']}")
        print()

    # Link audit
    links = report["link_audit"]
    print(f"INTERNAL LINKS:")
    print(f"  Links checked: {links['total_links_checked']}")
    print(f"  Broken links: {len(links['broken_links'])}")
    print(f"  Orphan opportunities: {links['orphan_count']}")
    print()

    # Demo safety
    demo = report["demo_audit"]
    print(f"DEMO SAFETY:")
    print(f"  Total: {demo['total']}")
    print(f"  Demo count: {demo['demo_count']}")
    print()

    # Critical issues detail
    critical_opps = [a for a in report["opp_audits"] if a["critical_count"] > 0]
    if critical_opps:
        print("OPPORTUNITIES WITH CRITICAL ISSUES:")
        for a in critical_opps:
            print(f"\n  {a['name']} ({a['readiness']}):")
            for issue in a["issues"]:
                if issue["severity"] == "CRITICAL":
                    print(f"    - {issue['message']}")
        print()

    # NEEDS_REVIEW opportunities
    review_opps = [a for a in report["opp_audits"] if a["readiness"] == "NEEDS_REVIEW"]
    if review_opps:
        print("OPPORTUNITIES NEEDING REVIEW:")
        for a in review_opps:
            print(f"\n  {a['name']}:")
            for issue in a["issues"]:
                if issue["severity"] == "WARNING":
                    print(f"    - {issue['message']}")
        print()

    print("=" * 60)


if __name__ == "__main__":
    report = generate_report()
    print_report(report)
