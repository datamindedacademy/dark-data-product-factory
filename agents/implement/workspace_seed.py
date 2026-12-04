"""Copy repo context into an implement workspace before each run."""

from __future__ import annotations

import shutil
import sys as _sys
from pathlib import Path

_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared"))
from leuven.workspace_specs import copy_specs

HERE = Path(__file__).resolve().parent


def seed(workspace: Path) -> None:
    """Specs and SQL templates (readable inside the workspace guard)."""
    copy_specs(workspace)

    sql_src = HERE / "sql"
    if sql_src.is_dir():
        dest_dir = workspace / "sql"
        dest_dir.mkdir(parents=True, exist_ok=True)
        for path in sorted(sql_src.glob("*.sql")):
            shutil.copy2(path, dest_dir / path.name)