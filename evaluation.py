"""Execute acceptance checks and write actual outcomes to evaluation.csv."""
from __future__ import annotations
import csv
from pathlib import Path
from tools import dispatch_tool
from pipeline import plain_python_pipeline, langchain_pipeline
from agent import answer_question
from prompt_parser import parse_response

CASES = []

def check(test_id, description, expected, fn):
    try:
        actual_value = fn()
        actual = str(actual_value)
        passed = bool(expected(actual_value))
        status = "PASS" if passed else "FAIL"
    except Exception as exc:
        actual = f"{type(exc).__name__}: {exc}"
        if test_id == "T05" and isinstance(exc, RuntimeError) and "LangChain is not installed" in str(exc):
            status = "SKIP"
        else:
            status = "PASS" if expected(exc) else "FAIL"
    CASES.append({
        "test_id": test_id, "description": description,
        "expected_result": description if False else "See test expectation in README.md",
        "actual_result": actual, "status": status
    })

def run():
    check("T01", "Course duration lookup returns 10 weeks",
          lambda x: isinstance(x, dict) and x.get("duration_weeks") == 10,
          lambda: dispatch_tool("course_duration", {"course_name": "Machine Learning"}))
    check("T02", "Prerequisite lookup returns Python Programming",
          lambda x: isinstance(x, dict) and "Python Programming" in x.get("prerequisites", []),
          lambda: dispatch_tool("course_prerequisites", {"course_name": "Deep Learning"}))
    check("T03", "Unknown action is rejected",
          lambda x: isinstance(x, ValueError) and "Unknown action" in str(x),
          lambda: dispatch_tool("delete_course", {"course_name": "Python Programming"}))
    check("T04", "Unexpected argument is rejected",
          lambda x: isinstance(x, ValueError) and "Unexpected argument" in str(x),
          lambda: dispatch_tool("course_duration", {"course_name": "Python Programming", "admin": True}))
    check("T05", "Plain and LangChain pipelines produce the same classification",
          lambda x: isinstance(x, tuple) and x[0] == x[1],
          lambda: (plain_python_pipeline("How long is Machine Learning?"), langchain_pipeline("How long is Machine Learning?")))
    check("T06", "Braces in input are handled as ordinary text",
          lambda x: isinstance(x, str) and "outside" in x,
          lambda: plain_python_pipeline("Explain {course_name} and {duration}"))
    check("T07", "Missing response field is detected safely",
          lambda x: isinstance(x, ValueError) and "answer" in str(x),
          lambda: parse_response({}))
    check("T08", "Empty first stage triggers fallback",
          lambda x: isinstance(x, dict) and x["fallback"] is True and len(x["tool_calls"]) == 0,
          lambda: answer_question(""))
    check("T09", "Unknown question uses counselor fallback",
          lambda x: isinstance(x, dict) and x["fallback"] is True,
          lambda: answer_question("Can you recommend a hostel?"))
    check("T10", "Agent uses no more than two tool calls",
          lambda x: isinstance(x, dict) and len(x["tool_calls"]) <= 2,
          lambda: answer_question("Tell me the duration and prerequisites for Deep Learning"))
    out = Path(__file__).parent / "evaluation.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["test_id", "description", "expected_result", "actual_result", "status"])
        writer.writeheader()
        writer.writerows(CASES)
    passed = sum(row["status"] == "PASS" for row in CASES)
    skipped = sum(row["status"] == "SKIP" for row in CASES)
    failed = sum(row["status"] == "FAIL" for row in CASES)
    print(f"Executed {len(CASES)} tests: {passed} PASS, {skipped} SKIP, {failed} FAIL")
    print(f"Evaluation written to {out}")
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    raise SystemExit(run())
