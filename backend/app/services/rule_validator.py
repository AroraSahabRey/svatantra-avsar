"""
Eligibility rule validation service.

Validates rule structure, field names, operators, and value types
before allowing saves to the database.
"""

from typing import Any, Dict, List, Optional, Tuple

# Allowed profile fields that rules can reference
ALLOWED_FIELDS = {
    "age": "number",
    "state": "string",
    "education_level": "string",
    "category": "string",
    "employment_status": "string",
    "has_business": "boolean",
    "business_stage": "string",
    "business_industries": "list",
    "business_capital": "string",
    "interests": "list",
    "date_of_birth": "date",
}

# Allowed operators and their expected value types
ALLOWED_OPERATORS = {
    "eq": "any",
    "neq": "any",
    "gt": "number",
    "gte": "number",
    "lt": "number",
    "lte": "number",
    "in": "list",
    "nin": "list",
    "contains": "any",
    "before": "date",
    "after": "date",
    "between": "list",
}

VALID_VALUE_TYPES = {"string", "number", "date", "boolean", "list"}
VALID_LOGIC = {"AND", "OR"}


class RuleValidationError(Exception):
    """Raised when a rule fails validation."""
    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__(f"Rule validation failed: {'; '.join(errors)}")


def validate_condition(condition: Dict[str, Any]) -> List[str]:
    """Validate a single condition. Returns list of error messages."""
    errors = []

    field = condition.get("field")
    operator = condition.get("operator")
    value = condition.get("value")
    value_type = condition.get("value_type")

    # Field validation
    if not field:
        errors.append("Condition missing 'field'")
    elif field not in ALLOWED_FIELDS:
        errors.append(f"Unknown field '{field}'. Allowed: {', '.join(sorted(ALLOWED_FIELDS.keys()))}")

    # Operator validation
    if not operator:
        errors.append("Condition missing 'operator'")
    elif operator not in ALLOWED_OPERATORS:
        errors.append(f"Unknown operator '{operator}'. Allowed: {', '.join(sorted(ALLOWED_OPERATORS.keys()))}")

    # Value type validation
    if value_type and value_type not in VALID_VALUE_TYPES:
        errors.append(f"Invalid value_type '{value_type}'. Allowed: {', '.join(sorted(VALID_VALUE_TYPES))}")

    # Value validation based on operator
    if operator in ("in", "nin") and not isinstance(value, list):
        errors.append(f"Operator '{operator}' requires a list value")
    elif operator == "between":
        if not isinstance(value, list) or len(value) != 2:
            errors.append("Operator 'between' requires a list of exactly 2 values")
    elif operator in ("gt", "gte", "lt", "lte"):
        if value is not None and not isinstance(value, (int, float)):
            errors.append(f"Operator '{operator}' requires a numeric value")

    # Value type consistency
    if value_type and value is not None:
        if value_type == "number" and not isinstance(value, (int, float)):
            if not (isinstance(value, list) and operator == "between"):
                errors.append(f"Value type is 'number' but value is not numeric")
        elif value_type == "boolean" and not isinstance(value, bool):
            errors.append(f"Value type is 'boolean' but value is not boolean")
        elif value_type == "list" and not isinstance(value, list):
            errors.append(f"Value type is 'list' but value is not a list")

    return errors


def validate_rule(rule: Dict[str, Any]) -> List[str]:
    """Validate a complete rule with conditions. Returns list of error messages."""
    errors = []

    logic = rule.get("logic", "AND")
    if logic not in VALID_LOGIC:
        errors.append(f"Invalid logic '{logic}'. Must be AND or OR")

    conditions = rule.get("conditions", [])
    if not conditions:
        errors.append("Rule must have at least one condition")

    for i, condition in enumerate(conditions):
        condition_errors = validate_condition(condition)
        for err in condition_errors:
            errors.append(f"Condition {i + 1}: {err}")

    return errors


def validate_rule_for_save(rule_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate a rule before saving.
    Returns (is_valid, list_of_errors).
    """
    errors = validate_rule(rule_data)
    return (len(errors) == 0, errors)


def human_readable_rule(rule: Dict[str, Any]) -> str:
    """Generate a human-readable description of a rule."""
    conditions = rule.get("conditions", [])
    logic = rule.get("logic", "AND")

    if not conditions:
        return "No conditions"

    parts = []
    for cond in conditions:
        field = cond.get("field", "unknown")
        operator = cond.get("operator", "?")
        value = cond.get("value")

        field_label = field.replace("_", " ").title()

        if operator == "eq":
            parts.append(f"{field_label} must be {value}")
        elif operator == "neq":
            parts.append(f"{field_label} must not be {value}")
        elif operator == "in":
            if isinstance(value, list):
                parts.append(f"{field_label} must be one of: {', '.join(str(v) for v in value)}")
            else:
                parts.append(f"{field_label} must be {value}")
        elif operator == "nin":
            if isinstance(value, list):
                parts.append(f"{field_label} must not be: {', '.join(str(v) for v in value)}")
            else:
                parts.append(f"{field_label} must not be {value}")
        elif operator == "gt":
            parts.append(f"{field_label} must be greater than {value}")
        elif operator == "gte":
            parts.append(f"{field_label} must be at least {value}")
        elif operator == "lt":
            parts.append(f"{field_label} must be less than {value}")
        elif operator == "lte":
            parts.append(f"{field_label} must be at most {value}")
        elif operator == "between":
            if isinstance(value, list) and len(value) == 2:
                parts.append(f"{field_label} must be between {value[0]} and {value[1]}")
            else:
                parts.append(f"{field_label} must be in a range")
        elif operator == "contains":
            parts.append(f"{field_label} must contain {value}")
        elif operator == "before":
            parts.append(f"{field_label} must be before {value}")
        elif operator == "after":
            parts.append(f"{field_label} must be after {value}")
        else:
            parts.append(f"{field_label} {operator} {value}")

    joiner = " AND " if logic == "AND" else " OR "
    return joiner.join(parts)
