"""Copy repo context into an intake workspace before each run."""

from __future__ import annotations

from pathlib import Path

from factory.workspace_specs import copy_specs


def seed(workspace: Path) -> None:
    """City counting rules in specs/ (readable inside the workspace guard)."""
    copy_specs(workspace)