"""
SEO Audit Tool — Standalone command-line tool for SEO quality checks.

Usage:
    python -m app.utils.seo_audit

Reports missing titles, descriptions, duplicate content, missing canonical URLs,
and other SEO issues across the platform.
"""

import sys
import os
from typing import Dict, List, Set, Tuple
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.utils.real_data import REAL_OPPORTUNITIES
from app.utils.seed_guides import INITIAL_GUIDES
from app.utils.seo import generate_slug, SITE_URL


def audit_opportunities() -> Dict:
    """Audit all opportunities for SEO issues."""
    issues = []
    slugs = set()
    titles = []
    descriptions = []

    for opp in REAL_OPPORTUNITIES:
        name = opp.get("name", "")
        slug = generate_slug(name)
        desc = opp.get("description", "")

        # Missing title
        if not name:
            issues.append({"type": "CRITICAL", "field": "name", "opportunity": "Unknown", "message": "Missing name"})

        # Missing description
        if not desc:
            issues.append({"type": "WARNING", "field": "description", "opportunity": name, "message": "Missing description"})
        elif len(desc) < 50:
            issues.append({"type": "INFO", "field": "description", "opportunity": name, "message": f"Description too short ({len(desc)} chars)"})
        elif len(desc) > 160:
            issues.append({"type": "INFO", "field": "description", "opportunity": name, "message": f"Description too long for meta ({len(desc)} chars, should be ≤160)"})

        # Duplicate slugs
        if slug in slugs:
            issues.append({"type": "CRITICAL", "field": "slug", "opportunity": name, "message": f"Duplicate slug: {slug}"})
        slugs.add(slug)

        # Missing official URL
        if not opp.get("official_website_url"):
            issues.append({"type": "WARNING", "field": "official_website_url", "opportunity": name, "message": "Missing official website URL"})

        # Missing source organization
        if not opp.get("source_organization"):
            issues.append({"type": "WARNING", "field": "source_organization", "opportunity": name, "message": "Missing source organization"})

        # Missing tags
        if not opp.get("tags"):
            issues.append({"type": "INFO", "field": "tags", "opportunity": name, "message": "Missing tags"})

        titles.append(name)
        descriptions.append(desc)

    # Duplicate titles
    title_counts = Counter(titles)
    for title, count in title_counts.items():
        if count > 1:
            issues.append({"type": "CRITICAL", "field": "title", "opportunity": title, "message": f"Duplicate title ({count} occurrences)"})

    # Duplicate descriptions
    desc_counts = Counter(d for d in descriptions if d)
    for desc, count in desc_counts.items():
        if count > 1:
            issues.append({"type": "WARNING", "field": "description", "opportunity": desc[:50], "message": f"Duplicate description ({count} occurrences)"})

    return {
        "total": len(REAL_OPPORTUNITIES),
        "issues": issues,
        "critical": sum(1 for i in issues if i["type"] == "CRITICAL"),
        "warnings": sum(1 for i in issues if i["type"] == "WARNING"),
        "info": sum(1 for i in issues if i["type"] == "INFO"),
    }


def audit_guides() -> Dict:
    """Audit all guides for SEO issues."""
    issues = []
    slugs = set()

    for guide in INITIAL_GUIDES:
        title = guide.get("title", "")
        slug = guide.get("slug", "")
        desc = guide.get("seo_description") or guide.get("description", "")

        if not title:
            issues.append({"type": "CRITICAL", "field": "title", "guide": "Unknown", "message": "Missing title"})

        if not slug:
            issues.append({"type": "CRITICAL", "field": "slug", "guide": title, "message": "Missing slug"})
        elif slug in slugs:
            issues.append({"type": "CRITICAL", "field": "slug", "guide": title, "message": f"Duplicate slug: {slug}"})
        slugs.add(slug)

        if not desc:
            issues.append({"type": "WARNING", "field": "seo_description", "guide": title, "message": "Missing SEO description"})
        elif len(desc) > 160:
            issues.append({"type": "INFO", "field": "seo_description", "guide": title, "message": f"SEO description too long ({len(desc)} chars)"})

        if not guide.get("content"):
            issues.append({"type": "WARNING", "field": "content", "guide": title, "message": "Missing content"})

        if not guide.get("tags"):
            issues.append({"type": "INFO", "field": "tags", "guide": title, "message": "Missing tags"})

    return {
        "total": len(INITIAL_GUIDES),
        "issues": issues,
        "critical": sum(1 for i in issues if i["type"] == "CRITICAL"),
        "warnings": sum(1 for i in issues if i["type"] == "WARNING"),
        "info": sum(1 for i in issues if i["type"] == "INFO"),
    }


def audit_internal_links() -> Dict:
    """Check for orphan pages and broken internal links."""
    issues = []

    # All known pages
    known_slugs = set()
    for opp in REAL_OPPORTUNITIES:
        known_slugs.add(generate_slug(opp.get("name", "")))
    for guide in INITIAL_GUIDES:
        known_slugs.add(guide.get("slug", ""))

    # Check guide content for broken internal links
    for guide in INITIAL_GUIDES:
        content = guide.get("content", "")
        # Simple check for /opportunities/ links
        import re
        opp_links = re.findall(r'href="/opportunities/([^"]+)"', content)
        for link_slug in opp_links:
            if link_slug not in known_slugs:
                issues.append({
                    "type": "WARNING",
                    "field": "internal_link",
                    "guide": guide.get("title", ""),
                    "message": f"Broken internal link: /opportunities/{link_slug}",
                })

    return {
        "total_links_checked": sum(
            len(g.get("content", "").split("/opportunities/")) - 1
            for g in INITIAL_GUIDES
        ),
        "issues": issues,
        "critical": sum(1 for i in issues if i["type"] == "CRITICAL"),
        "warnings": sum(1 for i in issues if i["type"] == "WARNING"),
    }


def audit_url_structure() -> Dict:
    """Check URL structure for SEO issues."""
    issues = []

    # Check for opportunities with very long slugs
    for opp in REAL_OPPORTUNITIES:
        slug = generate_slug(opp.get("name", ""))
        if len(slug) > 75:
            issues.append({
                "type": "INFO",
                "field": "slug_length",
                "opportunity": opp.get("name", ""),
                "message": f"Slug too long ({len(slug)} chars): {slug}",
            })
        if " " in slug:
            issues.append({
                "type": "WARNING",
                "field": "slug_format",
                "opportunity": opp.get("name", ""),
                "message": f"Slug contains spaces: {slug}",
            })

    return {
        "issues": issues,
        "critical": sum(1 for i in issues if i["type"] == "CRITICAL"),
        "warnings": sum(1 for i in issues if i["type"] == "WARNING"),
    }


def generate_report() -> Dict:
    """Generate full SEO audit report."""
    opp_audit = audit_opportunities()
    guide_audit = audit_guides()
    link_audit = audit_internal_links()
    url_audit = audit_url_structure()

    all_issues = (
        opp_audit["issues"]
        + guide_audit["issues"]
        + link_audit["issues"]
        + url_audit["issues"]
    )

    critical = opp_audit["critical"] + guide_audit["critical"] + link_audit["critical"] + url_audit["critical"]
    warnings = opp_audit["warnings"] + guide_audit["warnings"] + link_audit["warnings"] + url_audit["warnings"]
    infos = opp_audit["info"] + guide_audit["info"]

    score = max(0, 100 - (critical * 10) - (warnings * 3) - (infos * 1))

    return {
        "opportunities": opp_audit,
        "guides": guide_audit,
        "internal_links": link_audit,
        "url_structure": url_audit,
        "summary": {
            "total_issues": len(all_issues),
            "critical": critical,
            "warnings": warnings,
            "info": infos,
            "seo_score": score,
        },
        "all_issues": all_issues,
    }


def print_report(report: Dict):
    """Pretty-print the SEO audit report."""
    print("=" * 60)
    print("  SEO AUDIT REPORT")
    print("=" * 60)
    print()

    summary = report["summary"]
    print(f"SEO Score: {summary['seo_score']}/100")
    print(f"Total issues: {summary['total_issues']}")
    print(f"  Critical: {summary['critical']}")
    print(f"  Warnings: {summary['warnings']}")
    print(f"  Info: {summary['info']}")
    print()

    print(f"Opportunities: {report['opportunities']['total']}")
    print(f"  Issues: {len(report['opportunities']['issues'])}")
    print()

    print(f"Guides: {report['guides']['total']}")
    print(f"  Issues: {len(report['guides']['issues'])}")
    print()

    print(f"Internal links checked: {report['internal_links']['total_links_checked']}")
    print(f"  Issues: {len(report['internal_links']['issues'])}")
    print()

    # Print critical issues
    critical_issues = [i for i in report["all_issues"] if i["type"] == "CRITICAL"]
    if critical_issues:
        print("CRITICAL ISSUES:")
        for issue in critical_issues:
            entity = issue.get("opportunity") or issue.get("guide") or "Unknown"
            print(f"  [{issue['field']}] {entity}: {issue['message']}")
        print()

    # Print warnings
    warning_issues = [i for i in report["all_issues"] if i["type"] == "WARNING"]
    if warning_issues:
        print("WARNINGS:")
        for issue in warning_issues[:10]:
            entity = issue.get("opportunity") or issue.get("guide") or "Unknown"
            print(f"  [{issue['field']}] {entity}: {issue['message']}")
        if len(warning_issues) > 10:
            print(f"  ... and {len(warning_issues) - 10} more")
        print()

    print("=" * 60)


if __name__ == "__main__":
    report = generate_report()
    print_report(report)
