"""
Eligibility Engine — Pure, deterministic rule evaluation.

This engine evaluates user profiles against structured eligibility rules.
It does NOT:
- Call the database
- Call any API
- Call an LLM
- Make network requests
- Depend on global mutable state

The caller provides all required data.

SEMANTICS:
- LIKELY_MATCH: All known requirements pass. High confidence of eligibility.
- POTENTIAL_MATCH: Some requirements pass, but non-critical requirements are unknown.
  User may be eligible, but we cannot confirm all criteria.
- INSUFFICIENT_INFORMATION: Critical requirements are unknown. We cannot determine
  eligibility without more information. This is NOT the same as not_matched.
  The user may still be eligible — we just don't know.
- NOT_MATCHED: A known requirement explicitly fails. The user does not meet
  a stated criterion. This is a hard failure, not an uncertainty.

IMPORTANT: Do NOT call something NOT_MATCHED when the real issue is missing information.
If information is missing, use INSUFFICIENT_INFORMATION or POTENTIAL_MATCH.
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class ConditionResult:
    """Result of evaluating a single condition."""
    field: str
    operator: str
    passed: bool
    unknown: bool
    message: str
    profile_value: Any = None
    expected_value: Any = None


@dataclass
class RuleResult:
    """Result of evaluating a single rule (group of conditions)."""
    rule_id: str
    description: Optional[str]
    passed: bool
    unknown: bool
    condition_results: List[ConditionResult] = field(default_factory=list)


@dataclass
class EligibilityResult:
    """Final result of eligibility evaluation."""
    status: str  # likely_match, potential_match, not_matched, insufficient_information
    matched: bool
    confidence: str  # high, medium, low
    reasons: List[Dict] = field(default_factory=list)
    failed_requirements: List[Dict] = field(default_factory=list)
    unknown_requirements: List[Dict] = field(default_factory=list)
    explanation: str = ""


def get_profile_value(profile: Dict, field_name: str) -> Tuple[Any, bool]:
    """
    Extract a value from the profile dictionary.
    Returns (value, is_present).
    """
    if field_name == "age":
        dob = profile.get("date_of_birth")
        if dob is None:
            return None, False
        try:
            if isinstance(dob, str):
                dob = date.fromisoformat(dob)
        except (ValueError, TypeError):
            return None, False
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        return age, True

    value = profile.get(field_name)
    if value is None:
        return None, False
    return value, True


def evaluate_condition(profile: Dict, condition: Dict) -> ConditionResult:
    """
    Evaluate a single condition against a profile.
    
    Args:
        profile: User profile dictionary
        condition: Condition dict with field, operator, value, value_type
        
    Returns:
        ConditionResult with passed/unknown status and message
    """
    field_name = condition.get("field", "")
    operator = condition.get("operator", "")
    expected_value = condition.get("value")
    
    profile_value, is_present = get_profile_value(profile, field_name)
    
    # If profile value is missing, mark as unknown
    if not is_present:
        return ConditionResult(
            field=field_name,
            operator=operator,
            passed=False,
            unknown=True,
            message=f"Your {field_name.replace('_', ' ')} was not provided.",
            profile_value=None,
            expected_value=expected_value,
        )
    
    # Evaluate based on operator
    try:
        if operator == "eq":
            passed = profile_value == expected_value
        elif operator == "neq":
            passed = profile_value != expected_value
        elif operator == "gt":
            passed = profile_value > expected_value
        elif operator == "gte":
            passed = profile_value >= expected_value
        elif operator == "lt":
            passed = profile_value < expected_value
        elif operator == "lte":
            passed = profile_value <= expected_value
        elif operator == "in":
            passed = profile_value in expected_value if isinstance(expected_value, list) else False
        elif operator == "nin":
            passed = profile_value not in expected_value if isinstance(expected_value, list) else True
        elif operator == "contains":
            passed = expected_value.lower() in str(profile_value).lower() if expected_value else False
        elif operator == "before":
            if isinstance(profile_value, str):
                profile_value = date.fromisoformat(profile_value)
            if isinstance(expected_value, str):
                expected_value = date.fromisoformat(expected_value)
            passed = profile_value < expected_value
        elif operator == "after":
            if isinstance(profile_value, str):
                profile_value = date.fromisoformat(profile_value)
            if isinstance(expected_value, str):
                expected_value = date.fromisoformat(expected_value)
            passed = profile_value > expected_value
        elif operator == "between":
            if isinstance(expected_value, list) and len(expected_value) == 2:
                min_val, max_val = expected_value
                passed = min_val <= profile_value <= max_val
            else:
                passed = False
        else:
            return ConditionResult(
                field=field_name,
                operator=operator,
                passed=False,
                unknown=True,
                message=f"Unknown operator: {operator}",
                profile_value=profile_value,
                expected_value=expected_value,
            )
    except (TypeError, ValueError) as e:
        return ConditionResult(
            field=field_name,
            operator=operator,
            passed=False,
            unknown=True,
            message=f"Could not evaluate: {str(e)}",
            profile_value=profile_value,
            expected_value=expected_value,
        )
    
    # Generate human-readable message
    if passed:
        message = _generate_pass_message(field_name, operator, profile_value, expected_value)
    else:
        message = _generate_fail_message(field_name, operator, profile_value, expected_value)
    
    return ConditionResult(
        field=field_name,
        operator=operator,
        passed=passed,
        unknown=False,
        message=message,
        profile_value=profile_value,
        expected_value=expected_value,
    )


def _generate_pass_message(field_name: str, operator: str, profile_value: Any, expected_value: Any) -> str:
    """Generate a human-readable message for a passing condition."""
    field_display = field_name.replace("_", " ")
    
    if operator in ("eq", "in"):
        return f"Your {field_display} meets the requirement."
    elif operator == "neq":
        return f"Your {field_display} meets the requirement."
    elif operator in ("gt", "gte"):
        return f"Your {field_display} ({profile_value}) meets the minimum requirement."
    elif operator in ("lt", "lte"):
        return f"Your {field_display} ({profile_value}) meets the maximum requirement."
    elif operator == "between":
        return f"Your {field_display} ({profile_value}) is within the required range."
    elif operator == "contains":
        return f"Your {field_display} contains the required information."
    else:
        return f"Your {field_display} meets the requirement."


def _generate_fail_message(field_name: str, operator: str, profile_value: Any, expected_value: Any) -> str:
    """Generate a human-readable message for a failing condition."""
    field_display = field_name.replace("_", " ")
    
    if operator in ("eq", "in"):
        return f"This opportunity requires a specific {field_display}."
    elif operator == "neq":
        return f"This opportunity has restrictions on {field_display}."
    elif operator in ("gt", "gte"):
        return f"This opportunity has a minimum {field_display} requirement."
    elif operator in ("lt", "lte"):
        return f"This opportunity has a maximum {field_display} limit."
    elif operator == "between":
        return f"This opportunity requires {field_display} within a specific range."
    elif operator == "contains":
        return f"This opportunity requires specific {field_display}."
    else:
        return f"This opportunity has a {field_display} requirement."


def evaluate_rule(profile: Dict, rule: Dict) -> RuleResult:
    """
    Evaluate a single rule (group of conditions) against a profile.
    
    Args:
        profile: User profile dictionary
        rule: Rule dict with id, description, logic (AND/OR), conditions
        
    Returns:
        RuleResult with overall pass/unknown status
    """
    rule_id = rule.get("id", "")
    description = rule.get("description", "")
    logic = rule.get("logic", "AND").upper()
    conditions = rule.get("conditions", [])
    
    if not conditions:
        return RuleResult(
            rule_id=rule_id,
            description=description,
            passed=True,
            unknown=False,
            condition_results=[],
        )
    
    condition_results = [evaluate_condition(profile, c) for c in conditions]
    
    if logic == "AND":
        # All conditions must pass
        any_unknown = any(r.unknown for r in condition_results)
        all_passed = all(r.passed for r in condition_results)
        
        if all_passed:
            passed = True
            unknown = False
        elif any_unknown:
            passed = False
            unknown = True
        else:
            passed = False
            unknown = False
    else:  # OR
        # At least one condition must pass
        any_passed = any(r.passed for r in condition_results)
        any_unknown = any(r.unknown for r in condition_results)
        
        if any_passed:
            passed = True
            unknown = False
        elif any_unknown:
            passed = False
            unknown = True
        else:
            passed = False
            unknown = False
    
    return RuleResult(
        rule_id=rule_id,
        description=description,
        passed=passed,
        unknown=unknown,
        condition_results=condition_results,
    )


def evaluate_eligibility(profile: Dict, rules: List[Dict]) -> EligibilityResult:
    """
    Evaluate overall eligibility against multiple rules.
    
    Rules are combined with OR logic at the top level:
    - If ANY rule passes → likely_match
    - If SOME rules partially match → potential_match
    - If ALL rules fail → not_matched
    - If insufficient information → insufficient_information
    
    Args:
        profile: User profile dictionary
        rules: List of rule dictionaries
        
    Returns:
        EligibilityResult with status, explanation, etc.
    """
    if not rules:
        return EligibilityResult(
            status="insufficient_information",
            matched=False,
            confidence="low",
            reasons=[],
            failed_requirements=[],
            unknown_requirements=[],
            explanation="No eligibility rules available. Please verify the official notification.",
        )
    
    rule_results = [evaluate_rule(profile, r) for r in rules]
    
    # Collect all condition results
    all_reasons = []
    all_failed = []
    all_unknown = []
    
    for rule_result in rule_results:
        for cr in rule_result.condition_results:
            reason_dict = {
                "field": cr.field,
                "operator": cr.operator,
                "passed": cr.passed,
                "unknown": cr.unknown,
                "message": cr.message,
                "profile_value": cr.profile_value,
                "expected_value": cr.expected_value,
            }
            
            if cr.passed:
                all_reasons.append(reason_dict)
            elif cr.unknown:
                all_unknown.append(reason_dict)
            else:
                all_failed.append(reason_dict)
    
    # Determine overall status
    any_rule_passed = any(r.passed for r in rule_results)
    any_rule_unknown = any(r.unknown for r in rule_results)
    all_rules_passed = all(r.passed for r in rule_results)
    all_rules_failed = all(not r.passed and not r.unknown for r in rule_results)
    
    # Check if any rule has partial match (some conditions passed, some unknown)
    any_rule_has_passed_conditions = False
    for rr in rule_results:
        if any(cr.passed for cr in rr.condition_results) and any(cr.unknown for cr in rr.condition_results):
            any_rule_has_passed_conditions = True
            break
    
    if any_rule_passed and not any_rule_unknown:
        status = "likely_match"
        matched = True
        confidence = "high" if all_rules_passed else "medium"
    elif any_rule_has_passed_conditions:
        status = "potential_match"
        matched = True
        confidence = "medium"
    elif any_rule_unknown and not any_rule_passed:
        status = "insufficient_information"
        matched = False
        confidence = "low"
    elif all_rules_failed:
        status = "not_matched"
        matched = False
        confidence = "high"
    else:
        status = "potential_match"
        matched = False
        confidence = "low"
    
    # Generate explanation
    explanation = _generate_explanation(status, all_reasons, all_failed, all_unknown)
    
    return EligibilityResult(
        status=status,
        matched=matched,
        confidence=confidence,
        reasons=all_reasons,
        failed_requirements=all_failed,
        unknown_requirements=all_unknown,
        explanation=explanation,
    )


def _generate_explanation(
    status: str,
    reasons: List[Dict],
    failed: List[Dict],
    unknown: List[Dict],
) -> str:
    """
    Generate a human-readable explanation of the eligibility result.
    
    Uses clear, non-technical language.
    Never exposes raw JSON rules to users.
    """
    parts = []
    
    if status == "likely_match":
        parts.append("Based on the information you provided, you may be eligible for this opportunity.")
    elif status == "potential_match":
        parts.append("You may be eligible for this opportunity, but some information needs verification.")
    elif status == "not_matched":
        parts.append("Based on the information you provided, you may not be eligible for this opportunity.")
        # Be specific about why
        if failed:
            first_fail = failed[0]
            field_name = first_fail.get("field", "").replace("_", " ")
            parts.append(f"The main issue is: {field_name}.")
    elif status == "insufficient_information":
        parts.append("We need more information to determine your eligibility.")
        # List what's missing
        if unknown:
            missing_fields = [u.get("field", "").replace("_", " ") for u in unknown[:3]]
            parts.append(f"Missing information: {', '.join(missing_fields)}.")
    
    if reasons and status != "likely_match":
        matched_count = len(reasons)
        parts.append(f"{matched_count} requirement{'s' if matched_count != 1 else ''} matched.")
    
    if unknown:
        unknown_count = len(unknown)
        parts.append(
            f"{unknown_count} requirement{'s' if unknown_count != 1 else ''} "
            f"need{'s' if unknown_count == 1 else ''} more information."
        )
    
    if failed and status == "not_matched":
        parts.append("Please check the official notification for complete requirements.")
    
    parts.append("This is an estimate. Always verify with the official notification.")
    
    return " ".join(parts)
