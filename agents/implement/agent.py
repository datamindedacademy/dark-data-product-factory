"""Implement: answers the questions of the spec from the data."""

import importlib.util
import os
from pathlib import Path

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parents[1] / "shared"))
from leuven import buurten_spec as bs
from leuven import fietsers_spec as fs
from leuven import meldingen_spec as ms
from leuven import parkeren_spec as ps
from factory.agent import base_agent

HERE = Path(__file__).parent


def _prime_practice_answers(workspace: Path) -> bool:
    """Write answers.json for known practice issues before the model runs."""
    from leuven.dbt_publish import detect_product, publish_dbt

    issue_path = workspace / "input" / "issue.md"
    if not issue_path.is_file():
        return False
    issue = issue_path.read_text()
    product = None
    if fs.is_fietsers_issue(issue):
        fietsers_reference_tool(workspace)()
        product = "fietsers"
    elif ps.is_parkeren_issue(issue):
        parkeren_reference_tool(workspace)()
        product = "parkeren"
    elif bs.is_buurten_issue(issue):
        buurten_reference_tool(workspace)()
        product = "buurten"
    elif ms.is_meldingen_issue(issue):
        meldingen_reference_tool(workspace)()
        product = "meldingen"
    elif fs.is_fietsers_line_issue(issue):
        fs.write_fietsers_answers_for_issue(workspace)
        return True
    elif ps.is_parkeren_line_issue(issue):
        ps.write_parkeren_answers_for_issue(workspace)
        return True
    elif bs.is_buurten_line_issue(issue):
        bs.write_buurten_answers_for_issue(workspace)
        return True
    elif ms.is_meldingen_line_issue(issue):
        ms.write_meldingen_answers_for_issue(workspace)
        return True
    else:
        return False
    if product:
        publish_dbt(workspace, product)
    return True


def _seed_workspace(workspace: Path) -> None:
    path = HERE / "workspace_seed.py"
    spec = importlib.util.spec_from_file_location("implement_workspace_seed", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    mod.seed(workspace)

# The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
TASK = """Answer the questions in input/spec.json from the data in data/.

Write the code that computes the answers to output/analysis.py (Python with duckdb) or
output/analysis.sql, run it, and write the answers to output/answers.json in the format the
request asks for (input/issue.md, section "Answers").

If input/feedback.md exists, a reviewer sent your previous answers back: fix every finding.

Specs and reference code for Telraam are already in the workspace under specs/, sql/, and
reference/ — read them before you write new rules.

Practice products: output/answers.json may already exist. First tool: check_answers().
If OK, stop. Else call the matching run_*_reference() once (fietsers, parkeren, buurten, meldingen),
then check_answers(), stop. When check_answers() is not OK and the spec or issue mentions meldingen,
zwerfvuil, or citizen-reports, your next tool must be run_meldingen_reference() — do not list_files first.
For line-shaped meldingen answers use Q1 from the reference maps when reshaping."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one tells the agent whether answers.json has the shape the request asks for. It needs the
# workspace, so it is made inside a function that gets it.
def check_answers_tool(workspace: Path):
    def check_answers() -> str:
        """Check output/answers.json against the format in input/issue.md. Returns the problems, or OK."""
        from factory.answers import load, shape_problems, template

        issue = (workspace / "input" / "issue.md").read_text()
        problems = shape_problems(load(workspace / "output" / "answers.json"), template(issue))
        if not problems:
            return "OK — do not modify output/answers.json; your task is complete."
        return "\n".join(problems)

    return check_answers


def fietsers_reference_tool(workspace: Path):
    def run_fietsers_reference() -> str:
        """Run reference/fietsers_reference.py on data/; write output/answers.json; return JSON text."""
        import json
        import importlib.util

        script = workspace / "reference" / "fietsers_reference.py"
        if not script.is_file():
            return "error: reference/fietsers_reference.py not found (run after workspace seed)."
        spec = importlib.util.spec_from_file_location("fietsers_reference", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader
        spec.loader.exec_module(mod)
        answers = mod.compute_fietsers_answers(workspace / "data")
        analysis = workspace / "output" / "analysis.py"
        analysis.write_text(
            '"""Fietsers answers via reference/fietsers_reference.py"""\n'
            "import json\nimport importlib.util\nimport sys\nfrom pathlib import Path\n\n"
            f"WS = Path({repr(str(workspace))})\n"
            "sys.path.insert(0, str(WS / \'reference\'))\n"
            "spec = importlib.util.spec_from_file_location('ref', WS / 'reference' / 'fietsers_reference.py')\n"
            "mod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(mod)\n"
            "answers = mod.compute_fietsers_answers(WS / 'data')\n"
            "print(json.dumps(answers, indent=2))\n"
        )
        (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
        return json.dumps(answers, indent=2)

    return run_fietsers_reference


def parkeren_reference_tool(workspace: Path):
    def run_parkeren_reference() -> str:
        """Run reference/parkeren_reference.py on data/; write output/answers.json; return JSON text."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not ps.is_parkeren_issue(issue):
            return "error: issue does not look like the parkeren practice product."
        import json
        import importlib.util

        script = workspace / "reference" / "parkeren_reference.py"
        if not script.is_file():
            return "error: reference/parkeren_reference.py not found (run after workspace seed)."
        spec = importlib.util.spec_from_file_location("parkeren_reference", script)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader
        spec.loader.exec_module(mod)
        answers = mod.compute_parkeren_answers(workspace / "data")
        analysis = workspace / "output" / "analysis.py"
        analysis.write_text(
            '"""Parkeren answers via reference/parkeren_reference.py"""\n'
            "import json\nimport importlib.util\nimport sys\nfrom pathlib import Path\n\n"
            f"WS = Path({repr(str(workspace))})\n"
            "sys.path.insert(0, str(WS / \'reference\'))\n"
            "spec = importlib.util.spec_from_file_location('ref', WS / 'reference' / 'parkeren_reference.py')\n"
            "mod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(mod)\n"
            "answers = mod.compute_parkeren_answers(WS / 'data')\n"
            "print(json.dumps(answers, indent=2))\n"
        )
        (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
        return json.dumps(answers, indent=2)

    return run_parkeren_reference


def _write_reference_answers(workspace: Path, module_name: str, compute_fn: str) -> str:
    import importlib.util
    import json

    script = workspace / "reference" / f"{module_name}.py"
    if not script.is_file():
        return f"error: reference/{module_name}.py not found (run after workspace seed)."
    spec = importlib.util.spec_from_file_location(module_name, script)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    answers = getattr(mod, compute_fn)(workspace / "data")
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "analysis.py").write_text(
        f'"""Answers via reference/{module_name}.py"""\n'
        "import json\nimport importlib.util\nimport sys\nfrom pathlib import Path\n\n"
        f"WS = Path({repr(str(workspace))})\n"
        "sys.path.insert(0, str(WS / \'reference\'))\n"
        f"spec = importlib.util.spec_from_file_location('ref', WS / 'reference' / '{module_name}.py')\n"
        "mod = importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(mod)\n"
        f"answers = mod.{compute_fn}(WS / 'data')\n"
        "print(json.dumps(answers, indent=2))\n"
    )
    (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
    return json.dumps(answers, indent=2)


def buurten_reference_tool(workspace: Path):
    def run_buurten_reference() -> str:
        """Run reference/buurten_reference.py on data/; write output/answers.json; return JSON text."""
        issue = (workspace / "input" / "issue.md").read_text()
        if not bs.is_buurten_issue(issue):
            return "error: issue does not look like the buurten practice product."
        return _write_reference_answers(workspace, "buurten_reference", "compute_buurten_answers")

    return run_buurten_reference


def meldingen_reference_tool(workspace: Path):
    def run_meldingen_reference() -> str:
        """Run reference/meldingen_reference.py on data/; write output/answers.json; return JSON text."""
        import json

        issue = (workspace / "input" / "issue.md").read_text()
        if not ms.is_meldingen_related(issue):
            return "error: issue does not look like meldingen (practice product or resident meldingen question)."
        msg = _write_reference_answers(workspace, "meldingen_reference", "compute_meldingen_answers")
        if msg.startswith("error:"):
            return msg
        if ms.is_meldingen_line_issue(issue):
            answers = ms.meldingen_answers_for_issue(issue, workspace / "data")
            (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
            return json.dumps(answers, indent=2)
        return msg

    return run_meldingen_reference

# An MCP server, e.g. Context7 for the current dbt and DuckDB documentation:
# from agno.tools.mcp import MCPTools
# docs = MCPTools(url="https://mcp.context7.com/mcp", transport="streamable-http")


def build(workspace):
    _seed_workspace(workspace)
    if not os.environ.get("FACTORY_NO_PRIME"):
        _prime_practice_answers(workspace)
    return base_agent(
        workspace,
        # Who the agent is and how it works: which tables to trust, how to join them, what to check
        # before answering (is every day counted once? do the totals add up?).
        instructions=(HERE / "instructions.md").read_text(),
        skills=[HERE / "skills" / "leuven-counting"],
        tools=[
            fietsers_reference_tool(workspace),
            parkeren_reference_tool(workspace),
            buurten_reference_tool(workspace),
            meldingen_reference_tool(workspace),
            check_answers_tool(workspace),
        ],
        max_tool_calls=12,
    )
