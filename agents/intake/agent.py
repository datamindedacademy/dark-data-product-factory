"""Intake: turns the request into a spec that says how to answer each question.

The agent gets the request, the city's rules and a catalog of what exists (the dbt models and the raw
tables) in its first message, and two tools: run_sql to check a name or a range in the raw data, and
write_spec to save a spec that is valid against the contract. No file tools: it does not have to
explore the data to learn what is there, so it spends few turns.
"""

import sys
from pathlib import Path

from agno.agent import Agent
from pydantic import ValidationError

from factory import llm
from factory.agent import _load, sql_tool
from factory.contracts import Spec, json_schema

HERE = Path(__file__).parent
RULES = HERE.parent / "rules.md"  # the city's rules from the interviews, shared by every station
sys.path.insert(0, str(HERE.parent))
from finish import finish  # noqa: E402 - agents/ is not a package
from leuven_catalog import catalog as models_catalog  # noqa: E402

# The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
TASK = """Write the spec for the request with write_spec, as your instructions say."""


def write_spec_tool(ws: Path):
    def write_spec(spec: str) -> str:
        """Save the spec (a JSON object in the spec format) as output/spec.json. Returns OK, or why
        the JSON does not fit the format. On OK the run ends."""
        try:
            Spec.model_validate_json(spec)
        except ValidationError as exc:
            return f"Not saved, the spec does not fit the format:\n{exc}"
        (ws / "output").mkdir(exist_ok=True)
        (ws / "output" / "spec.json").write_text(spec)
        return finish("OK")  # ends the run, unless LINE_SUMMARY=1
    return write_spec


def instructions(ws: Path) -> str:
    issue = ws / "input" / "issue.md"
    return "\n\n".join([
        (HERE / "instructions.md").read_text(),
        "## The spec format\n\n" + json_schema("spec"),
        RULES.read_text(),
        "## What exists: the city's dbt models and the raw tables\n\n" + models_catalog(ws),
        "## Data catalog\n\nThe tables in data/, as run_sql sees them: columns, row count, 3 sample rows.\n\n"
        + catalog(ws),
        "## The request (input/issue.md)\n\n" + (issue.read_text() if issue.exists() else "(input/issue.md is missing)"),
    ])


def catalog(workspace) -> str:
    """Every table in data/ as run_sql sees it: columns with types, row count and 3 sample rows."""
    con = _load(workspace)  # the same loader as run_sql, so names and types match
    parts = []
    for (table,) in con.execute("select table_name from information_schema.tables order by 1").fetchall():
        cols = con.execute(f'describe "{table}"').fetchall()
        rows = con.execute(f'select count(*) from "{table}"').fetchone()[0]
        # a fixed random sample: the first rows are often edge cases (night hours with 0 counts)
        sample = con.execute(f'select * from "{table}" using sample reservoir(3 rows) repeatable (1)').fetchall()
        parts.append("\n".join([f"### {table} ({rows} rows)", ", ".join(f'"{c[0]}" {c[1]}' for c in cols),
                                "Sample rows:", " | ".join(c[0] for c in cols),  # ' | ' as run_sql: values hold commas
                                *(" | ".join(map(str, r)) for r in sample)]))
    return "\n\n".join(parts)


def build(workspace):
    return Agent(
        model=llm.model(None),
        instructions=instructions(workspace),
        tools=[sql_tool(workspace), write_spec_tool(workspace)],
        tool_call_limit=15,
        telemetry=False,
        # a 429 from the provider ends the run, and a station that ends scores 0: retry after 5, 10, 20 s
        retries=3, delay_between_retries=5, exponential_backoff=True,
    )
