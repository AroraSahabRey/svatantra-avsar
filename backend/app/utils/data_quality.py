"""
Data Quality Report — Standalone command-line tool.

Usage:
    python -m app.utils.data_quality

Checks data quality of the real opportunities in real_data.py.
Does NOT require a database connection.
"""

import sys
import os
from datetime import date, datetime
from typing import Dict, List, Tuple

# Add parent to path so we can import app modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.utils.real_data import REAL_OPPORTUNITIES
from app.utils.qa_profiles import REAL_RULES


def check_url(url: str) -> Tuple[bool, str]:
    """Basic URL validation."""
    if not url:
        return False, "empty"
    if not url.startswith("http"):
        return False, "missing protocol"
    if "." not in url:
        return False, "no domain"
    return True, "ok"


def check_opportunity_quality(opp: Dict) -> List[str]:
    """Check a single opportunity for quality issues."""
    issues = []

    # Missing name
    if not opp.get("name"):
        issues.append("CRITICAL: Missing name")

    # Missing description
    if not opp.get("description"):
        issues.append("CRITICAL: Missing description")

    # Missing source organization
    if not opp.get("source_organization"):
        issues.append("WARNING: Missing source organization")

    # Missing official URL
    official_url = opp.get("official_website_url", "")
    valid, reason = check_url(official_url)
    if not valid:
        issues.append(f"WARNING: Official URL invalid ({reason}): {official_url}")

    # Missing application URL (for schemes/business)
    if opp.get("category") in ("schemes", "business"):
        app_url = opp.get("application_url", "")
        if app_url:
            valid, reason = check_url(app_url)
            if not valid:
                issues.append(f"WARNING: Application URL invalid ({reason}): {app_url}")

    # Missing status
    if not opp.get("status"):
        issues.append("WARNING: Missing status")

    # Missing benefits
    if not opp.get("benefits"):
        issues.append("INFO: Missing benefits description")

    # Missing target_beneficiaries
    if not opp.get("target_beneficiaries"):
        issues.append("INFO: Missing target beneficiaries")

    # Missing tags
    tags = opp.get("tags", [])
    if not tags:
        issues.append("INFO: Missing tags")

    # Missing official_sources
    sources = opp.get("official_sources", [])
    if not sources:
        issues.append("WARNING: No official sources listed")

    # Check if any source has is_primary
    if sources and not any(s.get("is_primary") for s in sources):
        issues.append("INFO: No primary official source marked")

    # Category-specific checks
    category = opp.get("category", "")
    if category == "exams":
        if opp.get("min_age") is None:
            issues.append("INFO: Missing min_age for exam")
        if opp.get("max_age") is None:
            issues.append("INFO: Missing max_age for exam")
        if not opp.get("education_levels"):
            issues.append("INFO: Missing education_levels for exam")

    # Duplicate check (by name)
    # This is checked externally in the main report

    return issues


def check_rules_quality(rules: Dict) -> List[str]:
    """Check eligibility rules for quality issues."""
    issues = []

    for rule_id, rule_data in rules.items():
        name = rule_data.get("name", rule_id)
        rule_list = rule_data.get("rules", [])

        if not rule_list:
            issues.append(f"WARNING: {name} has no rules")
            continue

        for rule in rule_list:
            conditions = rule.get("conditions", [])
            if not conditions:
                issues.append(f"WARNING: {name} rule has no conditions")

            for cond in conditions:
                field = cond.get("field", "")
                operator = cond.get("operator", "")
                value = cond.get("value")

                if not field:
                    issues.append(f"CRITICAL: {name} has condition with no field")
                if not operator:
                    issues.append(f"CRITICAL: {name} has condition with no operator")
                if value is None and operator not in ("exists",):
                    issues.append(f"WARNING: {name} condition has null value for {field}")

    return issues


def generate_report() -> Dict:
    """Generate a full data quality report."""
    report = {
        "total_opportunities": len(REAL_OPPORTUNITIES),
        "by_category": {},
        "by_status": {},
        "issues": [],
        "rules_quality": [],
        "summary": {},
    }

    # Count by category
    for opp in REAL_OPPORTUNITIES:
        cat = opp.get("category", "unknown")
        report["by_category"][cat] = report["by_category"].get(cat, 0) + 1

    # Count by status
    for opp in REAL_OPPORTUNITIES:
        status = opp.get("status", "unknown")
        report["by_status"][status] = report["by_status"].get(status, 0) + 1

    # Check each opportunity
    all_issues = []
    for opp in REAL_OPPORTUNITIES:
        issues = check_opportunity_quality(opp)
        if issues:
            all_issues.append({
                "opportunity": opp.get("name", "Unknown"),
                "issues": issues,
            })

    report["opportunities_with_issues"] = len(all_issues)
    report["issue_details"] = all_issues

    # Check rules
    rule_issues = check_rules_quality(REAL_RULES)
    report["rules_quality"] = rule_issues

    # Summary
    critical = sum(1 for item in all_issues for i in item["issues"] if i.startswith("CRITICAL"))
    warnings = sum(1 for item in all_issues for i in item["issues"] if i.startswith("WARNING"))
    infos = sum(1 for item in all_issues for i in item["issues"] if i.startswith("INFO"))
    rule_critical = sum(1 for i in rule_issues if i.startswith("CRITICAL"))
    rule_warnings = sum(1 for i in rule_issues if i.startswith("WARNING"))

    report["summary"] = {
        "critical_issues": critical,
        "warnings": warnings,
        "info_items": infos,
        "rule_critical": rule_critical,
        "rule_warnings": rule_warnings,
        "total_issues": critical + warnings + infos + rule_critical + rule_warnings,
        "quality_score": max(0, 100 - (critical * 10) - (warnings * 3) - (rule_critical * 5) - (rule_warnings * 2)),
    }

    return report


def print_report(report: Dict):
    """Pretty-print the report."""
    print("=" * 60)
    print("  DATA QUALITY REPORT")
    print("=" * 60)
    print()

    print(f"Total opportunities: {report['total_opportunities']}")
    print()

    print("By category:")
    for cat, count in sorted(report["by_category"].items()):
        print(f"  {cat}: {count}")
    print()

    print("By status:")
    for status, count in sorted(report["by_status"].items()):
        print(f"  {status}: {count}")
    print()

    print("Issues found:")
    print(f"  Critical: {report['summary']['critical_issues']}")
    print(f"  Warnings: {report['summary']['warnings']}")
    print(f"  Info: {report['summary']['info_items']}")
    print(f"  Rule critical: {report['summary']['rule_critical']}")
    print(f"  Rule warnings: {report['summary']['rule_warnings']}")
    print(f"  Quality score: {report['summary']['quality_score']}/100")
    print()

    if report["issue_details"]:
        print("Opportunity issues:")
        for item in report["issue_details"]:
            print(f"\n  {item['opportunity']}:")
            for issue in item["issues"]:
                print(f"    - {issue}")

    if report["rules_quality"]:
        print("\nRules quality issues:")
        for issue in report["rules_quality"]:
            print(f"  - {issue}")

    print()
    print("=" * 60)


if __name__ == "__main__":
    report = generate_report()
    print_report(report)
