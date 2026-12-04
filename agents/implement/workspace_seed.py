"""Copy repo context into an implement workspace before each run."""

from __future__ import annotations

import shutil
from pathlib import Path

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parents[1] / "shared"))
from factory import paths
from leuven.workspace_specs import copy_specs

HERE = Path(__file__).resolve().parent


def seed(workspace: Path) -> None:
    """Specs, reference SQL, and fietsers oracle script (readable inside the workspace guard)."""
    copy_specs(workspace)

    sql_src = HERE / "sql" / "fietsers.sql"
    if sql_src.is_file():
        dest_dir = workspace / "sql"
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sql_src, dest_dir / "fietsers.sql")

    dest_dir = workspace / "reference"
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(HERE.parent / "shared" / "leuven", dest_dir / "leuven", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    for name in (
        "fietsers_reference.py",
        "parkeren_reference.py",
        "buurten_reference.py",
        "meldingen_reference.py",
    ):
        ref_src = HERE.parent / "shared" / "leuven" / name
        if ref_src.is_file():
            shutil.copy2(ref_src, dest_dir / name)