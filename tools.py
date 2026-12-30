"""Read-only course catalog tools and validated dispatcher."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).parent / "data" / "courses.json"

def load_catalog() -> list[dict[str, Any]]:
    with CATALOG_PATH.open(encoding="utf-8") as f:
        return json.load(f)

CATALOG = load_catalog()

# Tool contracts: only these argument fields are accepted.
TOOL_SCHEMAS = {
    "course_duration": {"required": {"course_name": str}, "optional": set()},
    "course_prerequisites": {"required": {"course_name": str}, "optional": set()},
}
ALLOWED_ACTIONS = set(TOOL_SCHEMAS)

def _validate(action: str, arguments: Any) -> dict[str, Any]:
    if action not in ALLOWED_ACTIONS:
        raise ValueError(f"Unknown action: {action}")
    if not isinstance(arguments, dict):
        raise TypeError("Tool arguments must be a dictionary.")
    schema = TOOL_SCHEMAS[action]
    allowed = set(schema["required"]) | schema["optional"]
    unexpected = set(arguments) - allowed
    missing = set(schema["required"]) - set(arguments)
    if unexpected:
        raise ValueError(f"Unexpected argument field(s): {', '.join(sorted(unexpected))}")
    if missing:
        raise ValueError(f"Missing argument field(s): {', '.join(sorted(missing))}")
    for field, expected_type in schema["required"].items():
        if not isinstance(arguments[field], expected_type) or not arguments[field].strip():
            raise TypeError(f"'{field}' must be a non-empty string.")
    return arguments

def _find_course(course_name: str) -> dict[str, Any] | None:
    return next((c for c in CATALOG if c["name"].casefold() == course_name.casefold()), None)

def course_duration(course_name: str) -> dict[str, Any]:
    course = _find_course(course_name)
    if not course:
        return {"found": False, "message": f"I couldn't find a course named '{course_name}'."}
    return {"found": True, "course": course["name"], "duration_weeks": course["duration_weeks"]}

def course_prerequisites(course_name: str) -> dict[str, Any]:
    course = _find_course(course_name)
    if not course:
        return {"found": False, "message": f"I couldn't find a course named '{course_name}'."}
    return {"found": True, "course": course["name"], "prerequisites": course["prerequisites"]}

def dispatch_tool(action: str, arguments: Any) -> dict[str, Any]:
    """Validate and dispatch only allowlisted read-only actions."""
    args = _validate(action, arguments)
    if action == "course_duration":
        return course_duration(**args)
    if action == "course_prerequisites":
        return course_prerequisites(**args)
    raise ValueError(f"Unknown action: {action}")  # defensive guard
