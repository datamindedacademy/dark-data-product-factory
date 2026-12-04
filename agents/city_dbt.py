"""The city's dbt project in a workspace: put it there, build it, run dbt on it, query the built models.

Shared by implement (which answers through the project) and review (which recomputes on it).
"""

import shutil
import subprocess
import sys
from pathlib import Path

DBT_PROJECT = Path(__file__).parent / "dbt"  # the city's definitions as tested dbt models
DBT = Path("output") / "dbt"                 # where the line delivers it, relative to the workspace


def dbt(ws: Path, *args: str, timeout: int = 600) -> subprocess.CompletedProcess:
    """Run dbt on the project in the workspace, from the workspace (paths to data/ are relative)."""
    exe = str(Path(sys.executable).with_name("dbt"))
    return subprocess.run([exe, *args, "--project-dir", str(DBT), "--profiles-dir", str(DBT)],
                          cwd=ws, capture_output=True, text=True, timeout=timeout, check=False)


def tail(proc: subprocess.CompletedProcess, n: int = 3000) -> str:
    return (proc.stdout + proc.stderr)[-n:]


def prepare(ws: Path) -> None:
    """Put the dbt project in the workspace and build it. When it is already there, leave it."""
    if not (ws / DBT / "dbt_project.yml").is_file():
        shutil.copytree(DBT_PROJECT, ws / DBT, ignore=shutil.ignore_patterns("target", "logs", "*.duckdb*"))
        dbt(ws, "build", "--quiet")


def query_tool(ws: Path):
    def query(sql: str, max_rows: int = 50) -> str:
        """Run a DuckDB SQL query on the built models (each model is a table, e.g. SELECT * FROM
        parking_hours LIMIT 5). Returns the rows, or the error."""
        import duckdb

        con = duckdb.connect(str(ws / DBT / "leuven.duckdb"), read_only=True)
        try:
            cur = con.execute(sql)
            cols = [d[0] for d in cur.description or []]
            rows = cur.fetchmany(max_rows + 1)
        except Exception as exc:  # noqa: BLE001 - the error is the answer the agent needs
            return f"error: {exc}"
        finally:
            con.close()
        lines = [" | ".join(cols)] + [" | ".join(map(str, r)) for r in rows[:max_rows]]
        return "\n".join(lines) + (f"\n… more than {max_rows} rows" if len(rows) > max_rows else "")
    return query
