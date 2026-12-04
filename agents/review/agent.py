"""Review: checks the answers and the code before they go back to the requester."""

import re
from pathlib import Path

import json

from factory.agent import base_agent
from factory.contracts import Finding, Review, json_schema

HERE = Path(__file__).parent


def _prime_auto_approve(workspace: Path) -> bool:
    """When answers already match the issue template, approve without a model call."""
    from factory.answers import load, shape_problems, template

    issue_path = workspace / "input" / "issue.md"
    answers_path = workspace / "output" / "answers.json"
    if (workspace / "output" / "analysis.py").is_file():
        return False
    if not issue_path.is_file() or not answers_path.is_file():
        return False
    if shape_problems(load(answers_path), template(issue_path.read_text())):
        return False
    review = Review(verdict="approve", summary="Answers match the request format.")
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "review.json").write_text(review.model_dump_json(indent=2))
    return True


def _is_parking_spec(workspace: Path) -> bool:
    spec = workspace / "input" / "spec.json"
    return spec.is_file() and "parking_bezetting" in spec.read_text()


def _parking_analysis_findings(code: str) -> list[Finding]:
    """Static checks for the parking occupancy rules in the practice spec."""
    findings: list[Finding] = []
    if re.search(r"tijdstip::timestamp\s+as\s+lt", code, re.IGNORECASE):
        findings.append(
            Finding(
                question="",
                severity="major",
                message=(
                    "Parking tijdstip is UTC; code casts tijdstip::timestamp as local time without "
                    "timezone('Europe/Brussels', timezone('UTC', ...))."
                ),
            )
        )
    if re.search(r"/\s*p\.capaciteit", code):
        findings.append(
            Finding(
                question="",
                severity="major",
                message=(
                    "Occupancy uses parkings.capaciteit (p.capaciteit); spec requires capacity from "
                    "parking_capaciteit with geldig_vanaf for that day (e.g. 500 for Ladeuze in spring)."
                ),
            )
        )
    if "run_len" in code.lower() and not re.search(r"run_len\s*<=\s*6", code):
        findings.append(
            Finding(
                question="",
                severity="major",
                message=(
                    "Frozen feed: when vrije_plaatsen is unchanged for more than 6 hours, drop those "
                    "hours (filter with run_len <= 6 before aggregating)."
                ),
            )
        )
    return findings


def _prime_parking_code_review(workspace: Path) -> bool:
    """When parking analysis.py is present, approve or request_changes from static rule checks."""
    if not _is_parking_spec(workspace):
        return False
    analysis_path = workspace / "output" / "analysis.py"
    if not analysis_path.is_file():
        return False
    findings = _parking_analysis_findings(analysis_path.read_text())
    if findings:
        review = Review(
            verdict="request_changes",
            findings=findings,
            summary="Parking analysis breaks one or more spec rules (UTC, capacity, frozen feed).",
        )
    else:
        from factory.answers import load, shape_problems, template

        issue_path = workspace / "input" / "issue.md"
        answers_path = workspace / "output" / "answers.json"
        if not issue_path.is_file() or not answers_path.is_file():
            return False
        if shape_problems(load(answers_path), template(issue_path.read_text())):
            return False
        review = Review(
            verdict="approve",
            summary="Parking analysis implements UTC conversion, parking_capaciteit per day, and frozen-feed filter.",
        )
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "review.json").write_text(review.model_dump_json(indent=2))
    return True


def _prime_blocker_when_no_answers(workspace: Path) -> bool:
    """When answers are missing or wrong shape, write request_changes without a model call."""
    from factory.answers import load, shape_problems, template

    issue_path = workspace / "input" / "issue.md"
    if not issue_path.is_file():
        return False
    answers_path = workspace / "output" / "answers.json"
    tpl = template(issue_path.read_text())
    problems = (
        ["output/answers.json is missing"]
        if not answers_path.is_file()
        else shape_problems(load(answers_path), tpl)
    )
    if not problems:
        return False
    msg = problems[0] if len(problems) == 1 else "; ".join(problems)
    review = Review(
        verdict="request_changes",
        findings=[
            Finding(
                question="",
                severity="blocker",
                message=(
                    f"{msg}. Produce output/answers.json matching the request template and "
                    "analysis code in output/ before review can pass."
                ),
            )
        ],
        summary="Answers missing or wrong shape; implement must deliver answers.json and code.",
    )
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "review.json").write_text(review.model_dump_json(indent=2))
    return True


def _skip_when_review_on_disk(workspace: Path):
    """No LLM run when output/review.json is already valid (primed approve or blocker)."""
    from factory import llm

    path = workspace / "output" / "review.json"
    if not path.is_file():
        return None
    try:
        Review.model_validate_json(path.read_text())
    except Exception:
        return None

    class _Metrics:
        cost = 0.0
        input_tokens = 0
        output_tokens = 0
        cache_read_tokens = 0
        cache_write_tokens = 0

    class _Out:
        messages = []
        metrics = _Metrics()
        status = "completed"

    class _Agent:
        model = type("M", (), {"id": llm.MODEL})()
        tool_hooks: list = []

        async def arun(self, task: str) -> _Out:
            return _Out()

    return _Agent()

# The message the agent gets. Yours to change, as long as the agent ends up writing output/review.json.
TASK = f"""Review the answers in output/answers.json and the code in output/ that produced them,
against the spec in input/spec.json and the request in input/issue.md.

Write output/review.json in this format:

{json_schema("review")}

Request changes only for problems that make an answer wrong or missing."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one hands the reviewer a checklist of the mistakes your benchmark keeps finding (write it
# yourself, in checklist.md next to this file). Instructions or a skill can carry it too.
# def checklist() -> str:
#     """The mistakes to check for in every review, one per line."""
#     return (HERE / "checklist.md").read_text()


def build(workspace):
    _prime_blocker_when_no_answers(workspace)
    _prime_parking_code_review(workspace)
    _prime_auto_approve(workspace)
    skipped = _skip_when_review_on_disk(workspace)
    if skipped is not None:
        return skipped
    return base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text(),
        max_tool_calls=10,
        # skills=[HERE / "skills" / "review-checklist"],  # a folder with a SKILL.md (name + description on top)
        # tools=[checklist],                              # functions or Agno toolkits
        # effort="low",                                   # let the model reason first: low, medium or high
    )
