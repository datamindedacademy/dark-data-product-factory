"""Implement: answers the questions of the spec from the data."""

from pathlib import Path

import importlib.util

from factory.agent import base_agent

HERE = Path(__file__).parent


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

If input/spec.json is the fietsers practice product (Brusselsestraat, telraam_uren, Q1–Q3), you
**must** call run_fietsers_reference(), then check_answers(). When check_answers() returns OK,
**stop** — do not run SQL, shell, or save_file to change output/answers.json. The reference matches
the product benchmark; specs/telraam.md summer +2 h is already baked into that script for this
product."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one tells the agent whether answers.json has the shape the request asks for. It needs the
# workspace, so it is made inside a function that gets it.
def check_answers_tool(workspace: Path):
    def check_answers() -> str:
        """Check output/answers.json against the format in input/issue.md. Returns the problems, or OK."""
        from factory.answers import load, shape_problems, template

        issue = (workspace / "input" / "issue.md").read_text()
        return "\n".join(shape_problems(load(workspace / "output" / "answers.json"), template(issue))) or "OK"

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
            "import json\nimport importlib.util\nfrom pathlib import Path\n\n"
            f"WS = Path({repr(str(workspace))})\n"
            "spec = importlib.util.spec_from_file_location('ref', WS / 'reference' / 'fietsers_reference.py')\n"
            "mod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(mod)\n"
            "answers = mod.compute_fietsers_answers(WS / 'data')\n"
            "print(json.dumps(answers, indent=2))\n"
        )
        (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
        return json.dumps(answers, indent=2)

    return run_fietsers_reference

# An MCP server, e.g. Context7 for the current dbt and DuckDB documentation:
# from agno.tools.mcp import MCPTools
# docs = MCPTools(url="https://mcp.context7.com/mcp", transport="streamable-http")


def build(workspace):
    _seed_workspace(workspace)
    return base_agent(
        workspace,
        # Who the agent is and how it works: which tables to trust, how to join them, what to check
        # before answering (is every day counted once? do the totals add up?).
        instructions=(HERE / "instructions.md").read_text(),
        skills=[HERE / "skills" / "leuven-counting"],
        tools=[fietsers_reference_tool(workspace), check_answers_tool(workspace)],
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
