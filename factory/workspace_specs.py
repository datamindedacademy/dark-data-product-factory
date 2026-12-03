"""Copy repo specs into an agent workspace (readable inside the workspace guard)."""

from __future__ import annotations

import shutil
from pathlib import Path

from factory import paths


def copy_specs(workspace: Path) -> None:
    specs_src = paths.ROOT / "specs"
    if specs_src.is_dir():
        shutil.copytree(specs_src, workspace / "specs", dirs_exist_ok=True)