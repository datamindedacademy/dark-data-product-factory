"""What every station may know about the city's data: the dbt models (from agents/dbt's schema.yml)
and the raw tables in the workspace (their header lines). No answers, only what exists."""

from pathlib import Path

import yaml

DBT_PROJECT = Path(__file__).parent / "dbt"


def catalog(ws: Path) -> str:
    models = yaml.safe_load((DBT_PROJECT / "models" / "schema.yml").read_text())["models"]
    lines = []
    for m in models:
        if m["name"] == "answers":
            continue
        lines.append(f"### {m['name']}\n{' '.join(m['description'].split())}")
        lines.append("Columns: " + "; ".join(f"{c['name']} ({c['description']})" for c in m["columns"]))
    lines.append("### Raw tables, only for what no model has: read_csv_auto('data/<table>.csv')")
    for f in sorted((ws / "data").glob("*.csv")):
        lines.append(f"{f.stem}: {f.open(encoding='utf-8-sig').readline().strip()}")
    return "\n\n".join(lines)
