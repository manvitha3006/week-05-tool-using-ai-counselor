"""Bounded counselor loop: at most two read-only tool calls."""
from __future__ import annotations
from tools import dispatch_tool

def answer_question(question: str) -> dict:
    q = question.casefold()
    calls = []
    course_names = [
        "Python Programming", "Web Development", "Machine Learning",
        "Deep Learning", "Database Systems", "Natural Language Processing"
    ]
    course = next((name for name in course_names if name.casefold() in q), None)

    if not course:
        return {
            "answer": "I can help with course duration and prerequisites. Please mention a course from the catalog.",
            "tool_calls": calls,
            "fallback": True
        }

    if any(word in q for word in ("duration", "long", "weeks")):
        calls.append({"action": "course_duration", "arguments": {"course_name": course}})
    if any(word in q for word in ("prerequisite", "before", "need to know")):
        calls.append({"action": "course_prerequisites", "arguments": {"course_name": course}})

    if not calls:
        return {
            "answer": "I can look up the duration or prerequisites. Which would you like to know?",
            "tool_calls": calls,
            "fallback": True
        }

    # Explicit hard bound, even if future routing logic adds more actions.
    calls = calls[:2]
    results = [dispatch_tool(item["action"], item["arguments"]) for item in calls]
    parts = []
    for result in results:
        if not result["found"]:
            parts.append(result["message"])
        elif "duration_weeks" in result:
            parts.append(f"{result['course']} takes {result['duration_weeks']} weeks.")
        else:
            prereqs = result["prerequisites"]
            parts.append(
                f"Prerequisites for {result['course']}: {', '.join(prereqs) if prereqs else 'None listed'}."
            )
    return {"answer": " ".join(parts), "tool_calls": calls, "fallback": False}
