"""Copy repo specs into an agent workspace (readable inside the workspace guard)."""

from __future__ import annotations

import shutil
from pathlib import Path

from pathlib import Path as _Path


def copy_specs(workspace: Path) -> None:
    specs_src = _Path(__file__).resolve().parents[1] / "specs"
    if specs_src.is_dir():
        shutil.copytree(specs_src, workspace / "specs", dirs_exist_ok=True)