"""Implement: answers the questions of the spec from the data."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

from factory.agent import base_agent

HERE = Path(__file__).parent

# The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
TASK = """Answer the questions in input/spec.json with the city's dbt project in output/dbt.

Write output/dbt/models/answers.sql: one row per number, with the columns question (Q1), key (the key
in the answer format, '' for a question with one number) and value (the number, not rounded). Select
from the core models with ref(), never from the CSV files. Then call build_answers: it builds the
project, runs its tests, and writes output/answers.json from your answers model, in the format the
request asks for (input/issue.md, section "Answers").

If input/feedback.md exists, a reviewer sent your previous answers back: fix every finding."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.
# This one tells the agent whether answers.json has the shape the request asks for. It needs the
# workspace, so it is made inside a function that gets it.
def check_answers_tool(workspace):
    def check_answers() -> str:
        """Check output/answers.json against the format in input/issue.md. Returns the problems, or OK."""
        from factory.answers import load, shape_problems, template
        issue = (workspace / "input" / "issue.md").read_text()
        return "\n".join(shape_problems(load(workspace / "output" / "answers.json"), template(issue))) or "OK"
    return check_answers

# An MCP server, e.g. Context7 for the current dbt and DuckDB documentation:
# from agno.tools.mcp import MCPTools
# docs = MCPTools(url="https://mcp.context7.com/mcp", transport="streamable-http")


def with_dbt_project(workspace):
    """Put the city's dbt project in the workspace as output/dbt, once: a rework round keeps what implement wrote."""
    target = workspace / "output" / "dbt"
    if not (target / "dbt_project.yml").is_file():
        shutil.copytree(HERE.parent / "dbt", target, ignore=shutil.ignore_patterns("target", "logs", "dbt_packages", "*.duckdb*"),
                        dirs_exist_ok=True)
    return workspace


def build_answers_tool(workspace):
    def build_answers() -> str:
        """Build the dbt project in output/dbt (models and tests), and write output/answers.json from its
        answers model. Returns what failed, or the answers."""
        dbt = str(Path(sys.executable).with_name("dbt"))
        where = ["--project-dir", "output/dbt", "--profiles-dir", "output/dbt"]
        build = subprocess.run([dbt, "build", *where, "--quiet"], cwd=workspace, capture_output=True, text=True, timeout=600)
        if build.returncode != 0:
            lines = [ln for ln in (build.stdout + build.stderr).splitlines() if any(w in ln for w in ("ERROR", "FAIL", "Error", "error", "rror in"))]
            return "dbt build failed:\n" + "\n".join(lines[-25:])[-3000:]
        show = subprocess.run([dbt, "show", "--select", "answers", "--output", "json", "--limit", "100000", "--quiet", *where],
                              cwd=workspace, capture_output=True, text=True, timeout=600)
        rows = json.loads(show.stdout)["show"]
        found = {}
        for r in rows:
            if r.get("key") in (None, ""):
                found[str(r["question"])] = r["value"]
            else:
                found.setdefault(str(r["question"]), {})[str(r["key"])] = r["value"]
        (workspace / "output" / "answers.json").write_text(json.dumps(found, indent=2))
        return "dbt build passed. output/answers.json:\n" + json.dumps(found)[:3000]
    return build_answers


def model_catalog(workspace) -> str:
    """The core models of the project with their columns, from its own yml: one place to keep them."""
    import yaml

    models = yaml.safe_load((workspace / "output" / "dbt" / "models" / "core" / "_core.yml").read_text())["models"]
    return "\n".join(f"- {m['name']}: {' '.join(m.get('description', '').split())}\n  columns: "
                     f"{', '.join(c['name'] for c in m.get('columns', []))}" for m in models)


def build(workspace):
    workspace = with_dbt_project(workspace)
    return base_agent(
        workspace,
        # Who the agent is and what to check, the models it can select from (the data rules are built into
        # them), then how to read a question (agents/interpretation.md).
        instructions="\n\n".join([(HERE / "instructions.md").read_text(),
                                   "## The models in output/dbt\n\n" + model_catalog(workspace),
                                   (HERE.parent / "interpretation.md").read_text()]),
        # skills=[HERE / "skills" / "leuven-data"],    # a folder with a SKILL.md (name + description on top)
        tools=[build_answers_tool(workspace), check_answers_tool(workspace)],  # functions, Agno toolkits or MCP servers
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
