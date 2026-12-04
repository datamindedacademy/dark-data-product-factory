"""Implement: answers the questions of the spec from the data."""

import importlib.util
import re
import sys
from pathlib import Path

from factory.agent import base_agent

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "shared"))  # agents/shared: code every station shares
from leuven_calendar import calendar_tools  # noqa: E402


def _load_neighbor(name: str):
    path = HERE / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def _seed_workspace(workspace: Path) -> None:
    mod = _load_neighbor("workspace_seed")
    mod.seed(workspace)


# The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
TASK = """Answer the questions in input/spec.json from the data in data/.

Read specs/ and sql/ for counting rules before you write queries.

Explore with run_sql on data/*.csv (each CSV is a table named after the file stem).
Write the code that computes the answers to output/analysis.py (Python with duckdb) or
output/analysis.sql, run it with shell, and write the answers to output/answers.json in the format
the request asks for (input/issue.md, section "Answers").

Use the SQL fragment tools for timezone and calendars — do not hand-roll UTC offsets or holiday lists.
You must calculate answers from the data; do not import oracle or reference scripts.

If input/feedback.md exists, a reviewer sent your previous answers back: fix every finding.

Write and run output/analysis.py or output/analysis.sql on data/ before check_answers().
Before you finish, call check_answers(). If it returns OK, stop — do not change output/answers.json."""


def _analysis_file(workspace: Path) -> Path | None:
    for name in ("analysis.py", "analysis.sql"):
        path = workspace / "output" / name
        if path.is_file():
            return path
    return None


_ORACLE_IN_ANALYSIS = re.compile(
    r"reference/|_reference|benchmark/products|read_(?:json|csv)[^\n]*answers\.json",
    re.IGNORECASE,
)


def _analysis_gate(workspace: Path) -> list[str]:
    analysis = _analysis_file(workspace)
    if analysis is None:
        return [
            "output/analysis.py or output/analysis.sql is missing "
            "(write and run code that reads data/)"
        ]
    if analysis.suffix == ".py":
        if _ORACLE_IN_ANALYSIS.search(analysis.read_text()):
            return [
                "analysis must compute from data/ only — do not import reference scripts "
                "or read benchmark answers.json"
            ]
    return []


def check_answers_tool(workspace: Path):
    def check_answers() -> str:
        """Check analysis code, then answers.json shape vs input/issue.md. Returns problems, or OK."""
        from factory.answers import load, shape_problems, template

        problems = list(_analysis_gate(workspace))
        issue = (workspace / "input" / "issue.md").read_text()
        problems.extend(shape_problems(load(workspace / "output" / "answers.json"), template(issue)))
        if not problems:
            return "OK — do not modify output/answers.json; your task is complete."
        return "\n".join(problems)

    return check_answers


def sql_fragment_tools():
    sf = _load_neighbor("sql_fragments")

    def telraam_local_time(utc_column: str) -> str:
        """SQL expression: UTC column → Europe/Brussels local timestamp (specs/telraam.md, specs/parking.md)."""
        return sf.telraam_local_time(utc_column)

    def public_holidays_2025_sql() -> str:
        """Comma-separated DATE literals for 2025 Belgian public holidays for SQL NOT IN (...)."""
        return sf.public_holidays_2025_sql()

    def gewone_werkdag_sql(date_expr: str) -> str:
        """SQL predicate: Mon–Fri excluding 2025 public holidays (specs/calendars.md)."""
        return sf.gewone_werkdag_sql(date_expr)

    def crew_working_day_hint() -> str:
        """Rules text for meldingen crew working days (resolution time)."""
        return sf.CREW_WORKING_DAY_HINT

    return telraam_local_time, public_holidays_2025_sql, gewone_werkdag_sql, crew_working_day_hint


def build(workspace):
    _seed_workspace(workspace)
    t_local, t_hol, t_gewone, t_crew = sql_fragment_tools()
    return base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text(),
        skills=[
            HERE / "skills" / "leuven-counting",
            HERE.parent / "skills" / "leuven-calendar",
        ],
        tools=[
            *calendar_tools(workspace),
            t_local,
            t_hol,
            t_gewone,
            t_crew,
            check_answers_tool(workspace),
        ],
        max_tool_calls=32,
    )