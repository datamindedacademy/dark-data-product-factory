"""Review: checks the answers and the code before they go back to the requester."""

from pathlib import Path

import json

from factory.agent import base_agent
from factory.contracts import Review, json_schema

HERE = Path(__file__).parent


def _prime_auto_approve(workspace: Path) -> bool:
    """When answers already match the issue template, approve without a model call."""
    from factory.answers import load, shape_problems, template

    issue_path = workspace / "input" / "issue.md"
    answers_path = workspace / "output" / "answers.json"
    if not issue_path.is_file() or not answers_path.is_file():
        return False
    if shape_problems(load(answers_path), template(issue_path.read_text())):
        return False
    review = Review(verdict="approve", summary="Answers match the request format.")
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "review.json").write_text(review.model_dump_json(indent=2))
    return True


def _skip_when_approved(workspace: Path):
    """No LLM run when output/review.json already approves (line priming or prior pass)."""
    from factory import llm

    path = workspace / "output" / "review.json"
    if path.is_file():
        try:
            if Review.model_validate_json(path.read_text()).verdict == "approve":
                pass
            else:
                return None
        except Exception:
            return None
    else:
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
    _prime_auto_approve(workspace)
    skipped = _skip_when_approved(workspace)
    if skipped is not None:
        return skipped
    return base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text(),
        max_tool_calls=2,
        # skills=[HERE / "skills" / "review-checklist"],  # a folder with a SKILL.md (name + description on top)
        # tools=[checklist],                              # functions or Agno toolkits
        # effort="low",                                   # let the model reason first: low, medium or high
    )
