"""Review: checks the answers and the code before they go back to the requester.

Like intake and implement, review reads nothing itself: the request, the spec, the answers, the code
that made them (answers.sql and the models it selects from), the rules, the checklist and the models
catalog are all in its first message. Its tools are for checking only: run_sql on the raw data (to
recompute an answer independently of the models the colleague used), query on the built models, and
write_review. No file tools and no shell.
"""

import re
import sys
from pathlib import Path

from agno.agent import Agent
from pydantic import ValidationError

from factory import llm
from factory.agent import sql_tool
from factory.contracts import Review, json_schema

HERE = Path(__file__).parent
RULES = HERE.parent / "rules.md"  # the city's rules from the interviews, shared by every station
sys.path.insert(0, str(HERE.parent))
from city_dbt import DBT, prepare, query_tool  # noqa: E402 - agents/ is not a package
from finish import finish  # noqa: E402
from leuven_catalog import catalog  # noqa: E402

# The message the agent gets. Yours to change, as long as the agent ends up writing output/review.json.
TASK = f"""Review the answers in output/answers.json and the code in output/ that produced them,
against the spec in input/spec.json and the request in input/issue.md.

Give your review with one call to write_review, in this format:

{json_schema("review")}

Request changes only for problems that make an answer wrong or missing."""


def write_review_tool(ws: Path):
    def write_review(review: str) -> str:
        """Check `review` (JSON in the review format) and write it to output/review.json.
        Returns OK (and the run ends), or what to fix."""
        try:
            r = Review.model_validate_json(review)
        except ValidationError as exc:
            return f"not in the review format, fix it and call write_review again:\n{exc}"
        (ws / "output" / "review.json").write_text(r.model_dump_json(indent=2))
        return finish("OK")  # ends the run, unless LINE_SUMMARY=1
    return write_review


def _read(path: Path) -> str:
    return path.read_text() if path.is_file() else f"({path.name} is missing)"


def code(ws: Path) -> str:
    """The code that made the answers: answers.sql and the models it selects from, when implement
    answered through the dbt project; else every .py and .sql file in output/ (a benchmark case)."""
    models = ws / DBT / "models"
    if (models / "answers.sql").is_file():
        sql = (models / "answers.sql").read_text()
        used = dict.fromkeys(re.findall(r"ref\(\s*['\"](\w+)['\"]\s*\)", sql))
        files = [models / "answers.sql"] + [models / f"{m}.sql" for m in used if (models / f"{m}.sql").is_file()]
    else:
        out = ws / "output"
        files = [f for f in sorted(out.rglob("*")) if f.suffix in {".py", ".sql"}
                 and DBT.name not in f.relative_to(out).parts[:1]]
    return "\n\n".join(f"### {f.relative_to(ws)}\n```\n{f.read_text()}\n```" for f in files) or "(no code found)"


def instructions(ws: Path) -> str:
    return "\n\n".join([
        (HERE / "instructions.md").read_text(),
        RULES.read_text(),
        "## Checklist\n\n" + (HERE / "checklist.md").read_text(),
        "## The models (built, in output/dbt)\n\n" + catalog(ws),
        "## The request (input/issue.md)\n\n" + _read(ws / "input" / "issue.md"),
        "## The spec (input/spec.json)\n\n" + _read(ws / "input" / "spec.json"),
        "## The answers (output/answers.json)\n\n" + _read(ws / "output" / "answers.json"),
        "## The code that made them\n\n" + code(ws),
    ])


def build(workspace):
    # Read before prepare(): in a benchmark case the dbt project is not there yet, and its placeholder
    # answers model is not the code under review.
    text = instructions(workspace)
    prepare(workspace)  # the city's dbt models, built in output/dbt (already there after implement)
    agent = Agent(
        model=llm.model(None),
        instructions=text,
        tools=[sql_tool(workspace), query_tool(workspace), write_review_tool(workspace)],
        tool_call_limit=20,
        telemetry=False,
    )
    # a 429 from the provider ends the run: retry after 5, 10, 20 s
    agent.retries, agent.delay_between_retries, agent.exponential_backoff = 3, 5, True
    return agent
