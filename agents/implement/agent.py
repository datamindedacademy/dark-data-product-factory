"""Implement: answers the questions of the spec from the data."""

import sys
from pathlib import Path

from factory.agent import base_agent

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))  # agents/, for the shared dbt_tools
import dbt_tools  # noqa: E402

# The message the agent gets. Yours to change, as long as the agent ends up writing output/answers.json.
TASK = """Answer the questions in input/spec.json from the dbt models in output/dbt.

Write the answers as output/dbt/models/answers.sql, then call build_answers, which builds it and
writes output/answers.json in the format the request asks for (input/issue.md, section "Answers").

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


def build(workspace):
    dbt_tools.prepare(workspace)  # copies agents/dbt to output/dbt and builds it
    return base_agent(
        workspace,
        # Who the agent is and what to check, the dbt project it answers from (the data rules are built
        # into its models and macros), then how to read a question (agents/interpretation.md).
        instructions="\n\n".join([(HERE / "instructions.md").read_text(),
                                   dbt_tools.list_models_tool(workspace)(),
                                   (HERE.parent / "interpretation.md").read_text()]),
        # skills=[HERE / "skills" / "leuven-data"],    # a folder with a SKILL.md (name + description on top)
        tools=[dbt_tools.list_models_tool(workspace), dbt_tools.query_models_tool(workspace),
               dbt_tools.build_answers_tool(workspace), check_answers_tool(workspace)],  # functions, Agno toolkits or MCP servers (docs)
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
