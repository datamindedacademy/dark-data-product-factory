"""Copy repo context into an implement workspace before each run."""

from __future__ import annotations

import shutil
from pathlib import Path

from factory import paths

HERE = Path(__file__).resolve().parent


def seed(workspace: Path) -> None:
    """Specs, reference SQL, and fietsers oracle script (readable inside the workspace guard)."""
    specs_src = paths.ROOT / "specs"
    if specs_src.is_dir():
        shutil.copytree(specs_src, workspace / "specs", dirs_exist_ok=True)

    sql_src = HERE / "sql" / "fietsers.sql"
    if sql_src.is_file():
        dest_dir = workspace / "sql"
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sql_src, dest_dir / "fietsers.sql")

    ref_src = paths.ROOT / "factory" / "fietsers_reference.py"
    if ref_src.is_file():
        dest_dir = workspace / "reference"
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ref_src, dest_dir / "fietsers_reference.py")