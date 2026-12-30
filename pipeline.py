"""Same three-step transformation in plain Python and LangChain."""
from __future__ import annotations

def normalize_question(question: str) -> str:
    return question.strip().lower()

def classify_question(question: str) -> str:
    # Braces in user text are data, not template syntax.
    if "{" in question or "}" in question:
        return "unknown"
    if "duration" in question or "long" in question or "weeks" in question:
        return "duration"
    if "prerequisite" in question or "before" in question or "need to know" in question:
        return "prerequisites"
    return "unknown"

def format_classification(kind: str) -> str:
    return {
        "duration": "The student is asking about course duration.",
        "prerequisites": "The student is asking about course prerequisites.",
        "unknown": "The question is outside the supported course-catalog topics."
    }[kind]

def plain_python_pipeline(question: str) -> str:
    # Step 1: normalize -> Step 2: classify -> Step 3: format
    normalized = normalize_question(question)
    category = classify_question(normalized)
    return format_classification(category)

def langchain_pipeline(question: str) -> str:
    """Framework version; uses the same three functions in the same order."""
    try:
        from langchain_core.runnables import RunnableLambda
    except ImportError as exc:
        raise RuntimeError(
            "LangChain is not installed. Run: pip install -r requirements.txt"
        ) from exc
    chain = (
        RunnableLambda(normalize_question)
        | RunnableLambda(classify_question)
        | RunnableLambda(format_classification)
    )
    return chain.invoke(question)
