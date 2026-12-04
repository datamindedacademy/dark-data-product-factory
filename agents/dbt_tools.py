"""The Leuven dbt project for the agents: copied into the workspace, built once, and three tools.

Every station's build() calls prepare(workspace) and adds the tools it needs. The project lives in
agents/dbt; in a run it is output/dbt in the workspace, which is what the organisers rebuild.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

TEMPLATE = Path(__file__).parent / "dbt"
DBT = Path("output") / "dbt"
DB = DBT / "leuven.duckdb"
_NOT_SOURCE = shutil.ignore_patterns("target", "logs", "dbt_packages", "*.duckdb*")


def _dbt(workspace: Path, *args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    exe = str(Path(sys.executable).with_name("dbt"))
    return subprocess.run([exe, *args, "--project-dir", str(DBT), "--profiles-dir", str(DBT)],
                          cwd=workspace, capture_output=True, text=True, timeout=timeout, check=False)


def _tail(proc: subprocess.CompletedProcess, n: int = 40) -> str:
    lines = [l for l in (proc.stdout + proc.stderr).splitlines()
             if any(w in l for w in ("ERROR", "FAIL", "Error", "error", "Done", "WARN", "Got ", "Compilation"))]
    return "\n".join(lines[-n:])


def prepare(workspace: Path) -> str:
    """Copy the project to output/dbt when it is not there yet, and build the models once (no tests:
    those ran when the project was made). Stations share a workspace, so the second one reuses it."""
    workspace = Path(workspace)
    project = workspace / DBT
    if not (project / "dbt_project.yml").is_file():
        shutil.copytree(TEMPLATE, project, ignore=_NOT_SOURCE, dirs_exist_ok=True)
    if (workspace / DB).is_file():
        return "ready"
    proc = _dbt(workspace, "build", "--resource-type", "seed", "--resource-type", "model", "--exclude", "answers")
    (project / "prepare.log").write_text(proc.stdout + proc.stderr)
    return "built" if proc.returncode == 0 else "dbt build failed: " + _tail(proc)


def _yml_docs(project: Path) -> list[str]:
    """Models and their columns from the yml files: name, description."""
    out = []
    for f in sorted((project / "models").rglob("*.yml")):
        doc = yaml.safe_load(f.read_text()) or {}
        for m in doc.get("models", []):
            if m["name"] == "answers":
                continue
            out.append(f"\n## {m['name']}  ({f.parent.name})\n{' '.join(str(m.get('description', '')).split())}")
            for c in m.get("columns", []):
                out.append(f"  - {c['name']}: {' '.join(str(c.get('description', '')).split())}")
    return out


def _macro_docs(project: Path) -> list[str]:
    """The rule macros: signature and the comment under it."""
    import re
    out = []
    for f in sorted((project / "macros" / "rules").glob("*.sql")):
        for m in re.finditer(r"{%\s*macro\s+(\w+\([^)]*\))\s*%}\s*{#-?(.*?)-?#}", f.read_text(), re.DOTALL):
            if m.group(1).startswith(("rule(", "is_city_rule(", "sql_list(")):
                continue
            out.append(f"\n### {' '.join(m.group(1).split())}\n{' '.join(m.group(2).split())}")
    return out


def list_models_tool(workspace: Path):
    def list_models() -> str:
        """The Leuven dbt project in output/dbt: the city's rules with their default values, the rule
        macros (call one with your own values for a rule the request defines differently), and every
        model with its columns. Query the models with query_models."""
        project = Path(workspace) / DBT
        vars_ = (yaml.safe_load((project / "dbt_project.yml").read_text()) or {}).get("vars", {})
        rules = [f"  {k}: {v}" for k, v in vars_.items() if not k.startswith("calendar_")]
        return "\n".join(["# The city's rules (the default of every rule macro)", *rules,
                          "\n# Rule macros (macros/rules/): use in answers.sql or query_models as {{ macro(...) }}",
                          *_macro_docs(project), "\n# Models (tables in output/dbt/leuven.duckdb)", *_yml_docs(project)])
    return list_models


def query_models_tool(workspace: Path):
    def query_models(sql: str, max_rows: int = 50) -> str:
        """Run a read-only SQL query on the built dbt models (dim_date, fct_telraam_hours, fct_residents,
        ...), by table name. SQL with jinja, e.g. select ... from {{ telraam_complete_days(7, 19) }} as d
        or {{ day_rules(rain_min_mm=0.5) }}, is compiled by dbt first (use {{ ref('model') }} there)."""
        ws = Path(workspace)
        if "{{" in sql or "{%" in sql:
            proc = _dbt(ws, "show", "--inline", sql, "--output", "json", "--limit", str(max_rows), "--quiet", timeout=300)
            if proc.returncode != 0:
                return "Error: " + (_tail(proc) or (proc.stdout + proc.stderr)[-2000:])
            try:
                rows = json.loads(proc.stdout)["show"]
            except (ValueError, KeyError):
                return proc.stdout[-4000:]
            return json.dumps(rows, default=str, indent=0)[:8000] or "(no rows)"
        import duckdb
        try:
            con = duckdb.connect(str(ws / DB), read_only=True)
            try:
                cur = con.execute(sql)
                cols = [d[0] for d in cur.description]
                rows = cur.fetchmany(max_rows)
            finally:
                con.close()
        except Exception as exc:  # noqa: BLE001 - shown to the agent
            return f"Error: {exc}"
        return "\n".join([" | ".join(cols), *(" | ".join(str(v) for v in r) for r in rows)]) or "(no rows)"
    return query_models


def build_answers_tool(workspace: Path):
    def build_answers() -> str:
        """Build output/dbt/models/answers.sql with dbt (one row per number: question, key, value; key
        '' for a question with one number) and every model it selects from, run their tests, and write
        output/answers.json from its rows.
        Returns dbt's errors, or the answers and any problem with their shape."""
        from factory.answers import shape_problems, template
        ws = Path(workspace)
        proc = _dbt(ws, "build", "--select", "+answers")
        if proc.returncode != 0:
            return "dbt build failed:\n" + (_tail(proc) or (proc.stdout + proc.stderr)[-3000:])
        import duckdb
        con = duckdb.connect(str(ws / DB), read_only=True)
        try:
            rows = con.execute("select question, key, cast(value as double) as value from answers").fetchall()
        finally:
            con.close()
        found: dict = {}
        for q, k, v in rows:
            if k in (None, ""):
                found[str(q)] = v
            else:
                found.setdefault(str(q), {})[str(k)] = v
        (ws / "output" / "answers.json").write_text(json.dumps(found, indent=2))
        tpl = template((ws / "input" / "issue.md").read_text()) if (ws / "input" / "issue.md").is_file() else {}
        problems = shape_problems(found, tpl) if tpl else []
        return json.dumps(found, indent=2) + ("\nProblems:\n" + "\n".join(problems) if problems else "\nShape OK")
    return build_answers
