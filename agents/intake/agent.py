"""Intake: turns the request into a spec that says how to answer each question."""

import shutil
from pathlib import Path

from factory.agent import base_agent
from factory.contracts import json_schema

HERE = Path(__file__).parent

# The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
TASK = f"""Read the request in input/issue.md. Write output/spec.json in this format:

{json_schema("spec")}

One entry in "questions" per numbered question of the request, with its id (Q1, Q2, ...).
Set "status" to "ready" when the data can answer every question."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one gives an overview of the data in one call: the tables with their row counts and the
# columns as run_sql sees them (the CSV files differ in delimiter and some start with a BOM). It
# needs the workspace, so it is made inside a function that gets it.
def list_tables_tool(workspace):
    def list_tables() -> str:
        """List the tables in data/ with their number of rows and their columns with types.
        Every table is also a table in run_sql."""
        import duckdb

        con = duckdb.connect()
        lines = []
        for f in sorted((workspace / "data").glob("*.csv")):
            src = f"read_csv_auto('{f}')"
            rows = con.execute(f"select count(*) from {src}").fetchone()[0]
            cols = ", ".join(f"{name} {kind}" for name, kind, *_ in con.execute(f"describe select * from {src}").fetchall())
            lines.append(f"{f.stem} ({rows} rows): {cols}")
        return "\n".join(lines)
    return list_tables


def with_dbt_project(workspace):
    """Put the city's dbt project in the workspace as output/dbt, once: a rework round keeps what implement wrote."""
    target = workspace / "output" / "dbt"
    if not (target / "dbt_project.yml").is_file():
        shutil.copytree(HERE.parent / "dbt", target, ignore=shutil.ignore_patterns("target", "logs", "dbt_packages", "*.duckdb*"),
                        dirs_exist_ok=True)
    return workspace


def build(workspace):
    return base_agent(
        with_dbt_project(workspace),
        # Who the agent is and how it works, then the city's rules from agents/rules.md, which review reads too.
        instructions=(HERE / "instructions.md").read_text() + "\n\n" + (HERE.parent / "rules.md").read_text(),
        # skills=[HERE / "skills" / "leuven-rules"],   # a folder with a SKILL.md (name + description on top)
        tools=[list_tables_tool(workspace)],             # functions or Agno toolkits
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
