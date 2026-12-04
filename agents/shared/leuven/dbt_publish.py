"""Copy the committed dbt project into a workspace and build it."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from factory import competition, paths

_DBT_SRC = paths.AGENTS / "dbt"
_IGNORE = shutil.ignore_patterns("target", "logs", "dbt_packages", "*.duckdb", "*.duckdb.*")


def detect_product(workspace: Path) -> str | None:
    """Return a practice product key when the issue text matches one."""
    from leuven import buurten_spec as bs
    from leuven import fietsers_spec as fs
    from leuven import meldingen_spec as ms
    from leuven import parkeren_spec as ps

    issue_path = workspace / "input" / "issue.md"
    if not issue_path.is_file():
        return None
    text = issue_path.read_text()
    if fs.is_fietsers_issue(text):
        return "fietsers"
    if ps.is_parkeren_issue(text):
        return "parkeren"
    if bs.is_buurten_issue(text):
        return "buurten"
    if ms.is_meldingen_issue(text):
        return "meldingen"
    return None


def publish_dbt(workspace: Path, product: str | None = None) -> str:
    """Copy agents/dbt to output/dbt and run dbt build. Returns a short status message."""
    if not _DBT_SRC.is_dir():
        return "error: agents/dbt not found"
    product = product or detect_product(workspace)
    if not product:
        return "skip: not a known practice product issue"
    dest = workspace / competition.DBT
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(_DBT_SRC, dest, ignore=_IGNORE)
    # The organisers rebuild with plain `dbt build`, no --vars: bake the product into the project.
    proj = dest / "dbt_project.yml"
    proj.write_text(re.sub(r"(?m)^(\s*product:\s*).*$", lambda m: m.group(1) + product, proj.read_text()))
    dbt = Path(sys.executable).with_name("dbt")
    where = ["--project-dir", str(competition.DBT), "--profiles-dir", str(competition.DBT)]
    proc = subprocess.run(
        [str(dbt), "build", *where],
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    if proc.returncode != 0:
        tail = (proc.stdout + proc.stderr)[-1500:]
        return f"error: dbt build failed: {tail}"
    return f"ok: dbt build ({product})"