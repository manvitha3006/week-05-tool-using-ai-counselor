# Campus AI Counselor – Tool-Using AI Assistant (Week 05)

A small, deterministic campus counselor that answers questions about fictional courses using two **read-only tools**: course duration and required prerequisites.

## Features

- Six fictional course records stored locally in `data/courses.json`.
- Two allowlisted tools with explicit argument schemas and validation.
- Dispatcher rejects unknown actions, missing fields, invalid values, and unexpected fields.
- Same three-step pipeline implemented in plain Python and LangChain.
- Prompt-template edge-case demonstrations for braces and missing output fields.
- Two-stage transformation with a deliberate empty first-stage output and fallback.
- Bounded counselor agent with a maximum of two tool calls.
- Executable evaluation suite that writes actual results to `evaluation.csv`.

## Requirements

- Python 3.10+
- `langchain-core` (for the framework pipeline)

## Setup and run

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
python main.py
```

Run acceptance tests and regenerate the evaluation file:

```bash
python evaluation.py
```

The test runner executes the checks and records observed outputs and PASS/FAIL results. Do not manually prefill the statuses.

## Tool contracts

| Tool | Required arguments | Optional arguments | Access |
|---|---|---|---|
| `course_duration` | `course_name: str` | None | Read-only |
| `course_prerequisites` | `course_name: str` | None | Read-only |

The dispatcher accepts only the two action names in the allowlist. Each tool accepts exactly one non-empty string field, `course_name`.

## Architecture and data types

```text
Student question
    str
    |
    v
Question normalizer
    str -> str
    |
    v
Intent classifier
    str -> Literal["duration", "prerequisites", "unknown"]
    |
    v
Counselor router / bounded agent
    str -> action + dict[str, str]
    |                         |
    |                         v
    |                 Argument validator
    |                   dict -> dict
    |                         |
    |                         v
    |                  Tool dispatcher
    |                    dict -> dict
    |                         |
    |              +----------+----------+
    |              v                     v
    |        course_duration     course_prerequisites
    |          dict -> dict          dict -> dict
    |              +----------+----------+
    |                         |
    v                         v
Response formatter <---- tool result dictionaries
    dict -> str
    |
    v
Student-facing answer: str
```

All catalog tools are read-only: they return data and never modify the JSON catalog.

## Plain Python vs LangChain

Both versions use the same three functions in the same order:

1. `normalize_question(str) -> str`
2. `classify_question(str) -> str`
3. `format_classification(str) -> str`

The plain version calls each function directly. The LangChain version composes the exact same functions with `RunnableLambda` and the `|` operator, then executes the chain with `.invoke()`.

## Prompt templates and parser edge cases

The `prompt_parser.py` module demonstrates safe template-variable substitution and explicit output validation without requiring an LLM/API key:

- **Braces:** `render_prompt()` inserts `What is {course_name}?` as a variable value, preserving the braces literally; braces are not parsed as template placeholders. If this text were inserted as a literal value into a Python format template, braces would need escaping as `{{` and `}}`; user input should instead be passed as a variable value.
- **Missing field:** `parse_response({})` raises a clear `ValueError` because the required `answer` field is missing, instead of allowing an uncontrolled `KeyError`.

## Sequential workflow and empty first stage

The counselor's bounded workflow deliberately supports an empty question. An empty first-stage input produces no course/action; the next stage returns a safe fallback asking the student to mention a catalog course. This is tested in `evaluation.py` (T08).

## Tool allowlist and bounded agent

- Allowed actions: `course_duration`, `course_prerequisites`.
- Unknown actions such as `delete_course` are rejected by the dispatcher.
- The agent returns a fallback for unknown or unsupported questions.
- The agent truncates planned actions to at most two tool calls and only invokes read-only allowlisted tools.

## Evaluation

Run `python evaluation.py` to execute the acceptance checks and update `evaluation.csv` with the actual observed output and status. The test data includes cases distinct from the simple interactive examples.

## Key observations

1. Separating argument validation from tool execution prevents unsupported actions and malformed arguments from reaching the catalog functions.
2. LangChain adds a composable pipeline abstraction, while the plain Python version is simpler and has no framework dependency.
3. A bounded tool loop and explicit fallback keep the counselor predictable when the question is empty, unsupported, or outside the catalog.

## Project structure

```text
week-05-tool-using-ai-counselor/
├── data/courses.json
├── outputs/sample_execution.txt
├── agent.py
├── evaluation.csv
├── evaluation.py
├── main.py
├── pipeline.py
├── README.md
├── requirements.txt
└── tools.py
```
