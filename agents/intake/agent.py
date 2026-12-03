"""Intake: turns the request into a spec that says how to answer each question."""

import importlib.util
import json
from pathlib import Path

from factory.agent import base_agent
from factory.contracts import json_schema
from factory import buurten_spec as bs
from factory import fietsers_spec as fs
from factory import infeasible_spec as inf
from factory import parkeren_spec as ps

HERE = Path(__file__).parent


def _seed_workspace(workspace: Path) -> None:
    path = HERE / "workspace_seed.py"
    spec = importlib.util.spec_from_file_location("intake_workspace_seed", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    mod.seed(workspace)


def _mentions_for_issue(issue_text: str) -> list[dict] | None:
    if fs.is_fietsers_issue(issue_text):
        return fs.FIETSERS_MENTIONS
    if ps.is_parkeren_issue(issue_text):
        return ps.PARKEREN_MENTIONS
    if bs.is_buurten_issue(issue_text):
        return bs.BUURTEN_MENTIONS
    if inf.is_parking_kosten_issue(issue_text):
        return inf.PARKING_KOSTEN_MENTIONS
    if inf.is_nachtlawaai_issue(issue_text):
        return inf.NACHTLAWAAI_MENTIONS
    return None


# The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
TASK = f"""Read the request in input/issue.md. Write output/spec.json in this format:

{json_schema("spec")}

One entry in "questions" per numbered question of the request, with its id (Q1, Q2, ...).
Set "status" to "ready" when the data can answer every question.

City counting rules are in the workspace under specs/. Read them before you write definitions.

For the fietsers practice request (Brusselsestraat, Telraam, Q1–Q3): call write_fietsers_spec()
then check_spec_keywords() before writing the spec by hand.

For the parkeren practice request (Ladeuze / Saturday parking occupancy, Q1–Q3): call
write_parkeren_spec() then check_spec_keywords().

For the buurten practice request (Naamsestraat-Noord population, Q1–Q4): call write_buurten_spec()
then check_spec_keywords().

For Jonas parking cost / queue (Q1–Q2 only, no occupancy spec): call write_parking_kosten_spec() then
check_spec_keywords().

For night-noise on the Oude Markt (Q1–Q2): call write_nachtlawaai_spec() then check_spec_keywords()."""


def write_fietsers_spec_tool(workspace: Path):
    def write_fietsers_spec() -> str:
        """If the issue is the fietsers practice product, write output/spec.json from specs/ rules and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not fs.is_fietsers_issue(issue):
            return "error: issue does not look like the fietsers practice product (Brusselsestraat + Telraam + Q1–Q3)."
        spec = fs.write_fietsers_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_fietsers_spec


def write_parkeren_spec_tool(workspace: Path):
    def write_parkeren_spec() -> str:
        """If the issue is the parkeren practice product, write output/spec.json from specs/parking.md and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not ps.is_parkeren_issue(issue):
            return "error: issue does not look like the parkeren practice product (parking / Ladeuze + Q1–Q3)."
        spec = ps.write_parkeren_spec(workspace)
        return json.dumps(spec, indent=2)

    return write_parkeren_spec


def write_buurten_spec_tool(workspace: Path):
    def write_buurten_spec() -> str:
        """If the issue is the buurten practice product, write output/spec.json from neighborhood rules and return JSON."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not bs.is_buurten_issue(issue):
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
        return "OK" if not missing else f"missing mention groups: {', '.join(missing)}"

    return check_spec_keywords


def build(workspace):
    _seed_workspace(workspace)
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
            check_spec_keywords_tool(workspace),
        ],
    )