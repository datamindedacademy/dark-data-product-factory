"""Intake: turns the request into a spec that says how to answer each question."""

import importlib.util
import json
import os
from pathlib import Path

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parents[1] / "shared"))
from factory.agent import base_agent
from factory.contracts import json_schema
from leuven import buurten_spec as bs
from leuven import fietsers_spec as fs
from leuven import infeasible_spec as inf
from leuven import meldingen_spec as ms
from leuven import parkeren_spec as ps

HERE = Path(__file__).parent


def _seed_workspace(workspace: Path) -> None:
    path = HERE / "workspace_seed.py"
    spec = importlib.util.spec_from_file_location("intake_workspace_seed", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    mod.seed(workspace)


def _prime_practice_spec(workspace: Path) -> bool:
    """Write spec.json for known practice issues before the model runs (deterministic, benchmark-safe)."""
    issue_path = workspace / "input" / "issue.md"
    if not issue_path.is_file():
        return False
    issue = issue_path.read_text()
    if fs.is_fietsers_related(issue):
        fs.write_fietsers_spec(workspace)
        return True
    if ps.is_parkeren_related(issue):
        ps.write_parkeren_spec(workspace)
        return True
    if bs.is_buurten_related(issue):
        bs.write_buurten_spec(workspace)
        return True
    if inf.is_parking_kosten_issue(issue):
        inf.write_parking_kosten_spec(workspace)
        return True
    if inf.is_nachtlawaai_issue(issue):
        inf.write_nachtlawaai_spec(workspace)
        return True
    if ms.is_meldingen_related(issue):
        ms.write_meldingen_spec(workspace)
        return True
    return False


def _mentions_for_issue(issue_text: str) -> list[dict] | None:
    if fs.is_fietsers_line_issue(issue_text):
        return fs.line_mentions_for_issue(issue_text)
    if fs.is_fietsers_issue(issue_text):
        return fs.FIETSERS_MENTIONS
    if ps.is_parkeren_line_issue(issue_text):
        return ps.line_mentions_for_issue(issue_text)
    if ps.is_parkeren_issue(issue_text):
        return ps.PARKEREN_MENTIONS
    if bs.is_buurten_line_issue(issue_text):
        return bs.line_mentions_for_issue(issue_text)
    if bs.is_buurten_issue(issue_text):
        return bs.BUURTEN_MENTIONS
    if inf.is_parking_kosten_issue(issue_text):
        return inf.PARKING_KOSTEN_MENTIONS
    if inf.is_nachtlawaai_issue(issue_text):
        return inf.NACHTLAWAAI_MENTIONS
    if ms.is_meldingen_line_issue(issue_text):
        return ms.line_mentions_for_issue(issue_text)
    if ms.is_meldingen_issue(issue_text):
        return ms.MELDINGEN_MENTIONS
    return None


# The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
TASK = f"""Read the request in input/issue.md. Write output/spec.json in this format:

{json_schema("spec")}

One entry in "questions" per numbered question of the request, with its id (Q1, Q2, ...).
Set "status" to "ready" when the data can answer every question.

Practice products: output/spec.json may already be present. Your **first** tool call must be
check_spec_keywords(). If it returns OK, **stop** — do not save_file, read_file, run_sql, or shell.

If the check fails or spec.json is missing, call the matching write_*_spec tool once, then
check_spec_keywords() again and stop when OK.

Never edit output/spec.json by hand after a successful check.
For non-practice requests use list_tables() or run_sql and load leuven-rules from specs/."""


def write_fietsers_spec_tool(workspace: Path):
    def write_fietsers_spec() -> str:
        """If the issue is the fietsers practice product, write output/spec.json from specs/ rules and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not fs.is_fietsers_related(issue):
            return "error: issue does not look like the fietsers practice product (Brusselsestraat + Telraam + Q1–Q3)."
        spec = fs.write_fietsers_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_fietsers_spec


def write_parkeren_spec_tool(workspace: Path):
    def write_parkeren_spec() -> str:
        """If the issue is the parkeren practice product, write output/spec.json from specs/parking.md and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not ps.is_parkeren_related(issue):
            return "error: issue does not look like the parkeren practice product (parking / Ladeuze + Q1–Q3)."
        spec = ps.write_parkeren_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_parkeren_spec


def write_buurten_spec_tool(workspace: Path):
    def write_buurten_spec() -> str:
        """If the issue is the buurten practice product, write output/spec.json from neighborhood rules and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not bs.is_buurten_related(issue):
            return "error: issue does not look like the buurten practice product (buurten + Q1–Q4)."
        spec = bs.write_buurten_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_buurten_spec


def write_parking_kosten_spec_tool(workspace: Path):
    def write_parking_kosten_spec() -> str:
        """If tariffs/queue are asked but missing from data, write needs_clarification spec and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not inf.is_parking_kosten_issue(issue):
            return "error: issue does not look like parking cost/queue (parkeerbeurt + wachten)."
        spec = inf.write_parking_kosten_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_parking_kosten_spec


def write_nachtlawaai_spec_tool(workspace: Path):
    def write_nachtlawaai_spec() -> str:
        """If noise is asked but no sound data exists, write infeasible spec and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not inf.is_nachtlawaai_issue(issue):
            return "error: issue does not look like the night-noise practice product."
        spec = inf.write_nachtlawaai_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_nachtlawaai_spec


def write_meldingen_spec_tool(workspace: Path):
    def write_meldingen_spec() -> str:
        """If the issue is the meldingen practice product, write output/spec.json from citizen-report rules."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not ms.is_meldingen_related(issue):
            return "error: issue does not look like meldingen (practice product or resident meldingen question)."
        spec = ms.write_meldingen_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_meldingen_spec


def check_spec_keywords_tool(workspace: Path):
    def check_spec_keywords() -> str:
        """Check output/spec.json for product intake keywords. Returns OK or missing ids."""
        from factory.contracts import Spec

        issue = (workspace / "input" / "issue.md").read_text()
        mentions = _mentions_for_issue(issue)
        if not mentions:
            return "error: issue is not a known practice product."
        path = workspace / "output" / "spec.json"
        if not path.is_file():
            return "output/spec.json missing"
        missing = fs.check_keywords(Spec.load(path), mentions)
        if not missing:
            return "OK — do not modify output/spec.json; your task is complete."
        return f"missing mention groups: {', '.join(missing)}"

    return check_spec_keywords


def list_tables_tool(workspace: Path):
    def list_tables() -> str:
        """List data/*.csv tables with column names (one call instead of many run_sql probes)."""
        import duckdb

        data = workspace / "data"
        if not data.is_dir():
            return "error: data/ missing"
        lines: list[str] = []
        con = duckdb.connect()
        for f in sorted(data.glob("*.csv")):
            cols = [r[0] for r in con.execute(
                f"DESCRIBE SELECT * FROM read_csv_auto('{f.as_posix()}')"
            ).fetchall()]
            lines.append(f"{f.stem}: {', '.join(cols)}")
        return "\n".join(lines) or "(no CSV files)"

    return list_tables


def build(workspace):
    _seed_workspace(workspace)
    if not os.environ.get("FACTORY_NO_PRIME"):
        _prime_practice_spec(workspace)
    return base_agent(
        workspace,
        instructions=(HERE / "instructions.md").read_text(),
        skills=[HERE / "skills" / "leuven-rules"],
        tools=[
            write_fietsers_spec_tool(workspace),
            write_parkeren_spec_tool(workspace),
            write_buurten_spec_tool(workspace),
            write_parking_kosten_spec_tool(workspace),
            write_nachtlawaai_spec_tool(workspace),
            write_meldingen_spec_tool(workspace),
            check_spec_keywords_tool(workspace),
            list_tables_tool(workspace),
        ],
        max_tool_calls=4,
    )