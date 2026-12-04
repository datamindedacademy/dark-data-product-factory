"""Review: checks the answers and the code before they go back to the requester."""

import importlib.util
import os
from pathlib import Path

from factory.agent import base_agent
from factory.contracts import Finding, Review, json_schema

HERE = Path(__file__).parent


def _load_spec_audit():
    path = HERE / "spec_audit.py"
    spec = importlib.util.spec_from_file_location("review_spec_audit", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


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
    """No LLM run when output/review.json is already valid (primed blocker only)."""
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


def _wrap_arun(agent, workspace: Path, spec_audit_mod):
    original = agent.arun

    async def arun(task: str):
        out = await original(task)
        spec_audit_mod.recover_review_if_missing(workspace, out)
        return out

    agent.arun = arun
    return agent


# The message the agent gets. Yours to change, as long as the agent ends up writing output/review.json.
TASK = f"""Review the answers in output/answers.json and the code in output/ that produced them,
against the spec in input/spec.json and the request in input/issue.md.

Do not read benchmark/, reference/, or *_reference modules — there is no oracle in this workspace.

Workflow (follow this order):
1. Read input/spec.json, input/issue.md, output/analysis.py (if present), output/answers.json (if present).
2. Call audit_analysis_against_spec(). If it returns Findings, call submit_review(request_changes, findings, summary) and stop — no long run_sql exploration.
3. If audit OK and analysis writes answers.json, call verify_answers_from_code().
4. Optional: at most 2 run_sql spot checks when you plan to approve.
5. Call submit_review(verdict, findings, summary) — required last step. Do not use save_file for the verdict.

Review format:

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
    # Review never primes approve — only shape blockers when FACTORY_NO_PRIME is unset.
    if not os.environ.get("FACTORY_NO_PRIME"):
        _prime_blocker_when_no_answers(workspace)
    skipped = _skip_when_review_on_disk(workspace)
    if skipped is not None:
        return skipped

    spec_audit = _load_spec_audit()
    audit, verify, submit = spec_audit.audit_tools(workspace)
    agent = base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text(),
        tools=[audit, verify, submit],
        max_tool_calls=32,
        effort="low",
        # skills=[HERE / "skills" / "review-checklist"],  # a folder with a SKILL.md (name + description on top)
        # tools=[checklist],                              # functions or Agno toolkits
    )
    return _wrap_arun(agent, workspace, spec_audit)