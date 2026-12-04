"""Copy repo context into an intake workspace before each run."""

from __future__ import annotations

from pathlib import Path

import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parents[1] / "shared"))
from leuven.workspace_specs import copy_specs


def seed(workspace: Path) -> None:
    """City counting rules in specs/ (readable inside the workspace guard)."""
    copy_specs(workspace)