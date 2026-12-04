"""Implement priming shapes meldingen line answers."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

from benchmark.core import Case
from benchmark.stages.line import request as line_request
from factory import paths


def test_implement_prime_meldingen_line_answers(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("FACTORY_NO_PRIME", raising=False)
    agent_path = paths.AGENTS / "implement" / "agent.py"
    spec = importlib.util.spec_from_file_location("implement_agent", agent_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)

    case = Case.load(paths.CASES / "line" / "line-06-zwerfvuil-2025.yaml")
    ws = tmp_path / "ws"
    (ws / "input").mkdir(parents=True)
    (ws / "data").mkdir()
    for f in paths.DATA.glob("*.csv"):
        (ws / "data" / f.name).symlink_to(f)
    (ws / "input" / "issue.md").write_text(line_request(case))

    mod._seed_workspace(ws)
    assert mod._prime_practice_answers(ws)

    answers = json.loads((ws / "output" / "answers.json").read_text())
    assert answers == {"Q1": case.expected["grading"]["value"]}