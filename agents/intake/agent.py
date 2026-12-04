"""Intake: turns the request into a spec that says how to answer each question."""

from pathlib import Path

import yaml

from factory import paths
from factory.agent import base_agent
from factory.contracts import json_schema

HERE = Path(__file__).parent

# The message the agent gets. Yours to change, as long as the agent ends up writing output/spec.json.
TASK = f"""Read the request in input/issue.md. Before you decide a question needs clarification or
is infeasible, call table_context with words from that question: do not decide the data is
missing from memory alone. Write output/spec.json in this format:

{json_schema("spec")}

One entry in "questions" per numbered question of the request, with its id (Q1, Q2, ...).
Set "status" to "ready" when the data can answer every question.

If input/feedback.md exists, a reviewer found the spec itself wrong or incomplete: fix every finding."""


# --- Your levers. Uncomment one, run the benchmark, keep it if the score goes up. ---------------

# A tool is a plain Python function: its name, arguments and docstring are what the model sees.


def _dbt_models(layer: str) -> dict[str, dict]:
    """name -> {description, columns: {name: description}}, read from the dbt project's schema.yml
    for one layer (staging or marts): agents/implement/dbt/models/<layer>/schema.yml."""
    schema = paths.AGENTS / "implement" / "dbt" / "models" / layer / "schema.yml"
    if not schema.exists():
        return {}
    models = (yaml.safe_load(schema.read_text()) or {}).get("models") or []
    return {m["name"]: {"description": m.get("description") or "",
                         "columns": {c["name"]: c.get("description") or "" for c in m.get("columns") or []}}
            for m in models}


def _raw_columns(csv: Path) -> list[str]:
    """Column names from a CSV's header line only, not the whole file: the dbt project has no yaml
    for the raw tables, so this is the cheapest way to know what is in one."""
    header = csv.open(encoding="utf-8", errors="replace").readline().rstrip("\n\r")
    delim = max(",;|\t", key=header.count)
    return [c.strip().strip('"') for c in header.split(delim)]


def _catalog() -> dict[str, dict]:
    """Every table the line can use, by layer: raw (data/*.csv, from the header line), staging and
    marts (agents/implement/dbt, from schema.yml). Built once per run and cached by the closure
    below, so a question that needs several lookups doesn't reread the files each time."""
    catalog = {f.stem: {"layer": "raw", "description": "", "columns": dict.fromkeys(_raw_columns(f), "")}
               for f in sorted(paths.DATA.glob("*.csv"))}
    for layer in ("staging", "marts"):
        catalog |= {name: {"layer": layer, **info} for name, info in _dbt_models(layer).items()}
    return catalog


def table_context_tool():
    cached: list[dict[str, dict]] = []

    def table_context(keywords: str = "") -> str:
        """The tables (raw CSV, dbt staging or marts model) whose name, description or a column
        matches a word of `keywords` (space-separated, case-insensitive), with every column of
        each match and its description where one exists. Call with no keywords to list just the
        table names across raw, staging and marts, to see what exists before narrowing down.
        Querying with the words of the question, before every table, keeps this cheap: it returns
        only the tables that could be relevant, not the whole catalog."""
        if not cached:
            cached.append(_catalog())
        catalog = cached[0]
        words = keywords.lower().split()

        def hit(name: str, info: dict) -> bool:
            haystack = " ".join([name, info["description"], *info["columns"], *info["columns"].values()])
            return not words or any(w in haystack.lower() for w in words)

        matches = {n: i for n, i in catalog.items() if hit(n, i)}
        if not matches:
            return f"No table matches {keywords!r}. All tables: {', '.join(sorted(catalog))}"
        lines = []
        for layer in ("raw", "staging", "marts"):
            names = sorted(n for n in matches if matches[n]["layer"] == layer)
            if not names:
                continue
            lines.append(f"## {layer}")
            for n in names:
                info = matches[n]
                lines.append(f"- {n}" + (f": {info['description']}" if info["description"] else ""))
                if words:  # the no-keywords overview stays to names only, on purpose: that call is cheap
                    for c, d in info["columns"].items():
                        lines.append(f"    - {c}" + (f": {d}" if d else ""))
        return "\n".join(lines)

    return table_context


def build(workspace):
    return base_agent(
        workspace,
        # Who the agent is and how it works. The city's rules from the interviews could go here,
        # or in a skill so implement and review can share them.
        instructions=(HERE / "instructions.md").read_text(),
        tools=[table_context_tool()],                  # functions, Agno toolkits or MCP servers
        # skills=[HERE / "skills" / "leuven-rules"],   # a folder with a SKILL.md (name + description on top)
        # effort="low",                                  # let the model reason first: low, medium or high
        # max_tool_calls=40,                             # the run stops after this many tool calls
    )
