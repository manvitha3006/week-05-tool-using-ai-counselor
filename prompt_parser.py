"""Prompt-template and output-parser edge-case demonstrations.

No LLM/API call is needed: this isolates formatting and output validation behavior.
"""
from string import Template

def render_prompt(question: str) -> str:
    # Template placeholders are controlled by the application; user braces remain literal.
    template = Template("You are a campus counselor. Answer this question: $question")
    return template.substitute(question=question)

def parse_response(response: dict) -> str:
    if not isinstance(response, dict) or "answer" not in response:
        raise ValueError("Invalid counselor response: required field 'answer' is missing.")
    if not isinstance(response["answer"], str):
        raise TypeError("Response field 'answer' must be a string.")
    return response["answer"]

if __name__ == "__main__":
    print(render_prompt("What is {course_name}?"))
    try:
        parse_response({})
    except ValueError as exc:
        print("Parser validation:", exc)
