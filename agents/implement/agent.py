"""Implement: answers the questions of the spec from the data."""

import shutil
from pathlib import Path

from factory.agent import base_agent

HERE = Path(__file__).parent

# The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
TASK = """Answer the questions in input/spec.json from the data in data/.

Write the code that computes the answers to output/analysis.py (Python with duckdb) or
output/analysis.sql, run it, and write the answers to output/answers.json in the format the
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


def build(workspace):
    return base_agent(
        with_dbt_project(workspace),
        # Who the agent is and what to check before answering, then the city's rules from agents/rules.md,
        # which intake and review read too.
        instructions=(HERE / "instructions.md").read_text() + "\n\n" + (HERE.parent / "rules.md").read_text(),
        # skills=[HERE / "skills" / "leuven-data"],    # a folder with a SKILL.md (name + description on top)
        tools=[check_answers_tool(workspace)],           # functions, Agno toolkits or MCP servers (docs)
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
