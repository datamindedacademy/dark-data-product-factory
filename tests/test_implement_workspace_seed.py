"""Implement workspace gets specs and reference files inside the guard."""

from __future__ import annotations

import shutil
from pathlib import Path

import importlib.util

from factory import paths, workspace


def _seed_module():
    spec = importlib.util.spec_from_file_location(
        "workspace_seed", paths.AGENTS / "implement" / "workspace_seed.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_implement_seed_copies_specs_and_reference(tmp_path: Path) -> None:
    run_dir = tmp_path / "run"
    ws = workspace.create(run_dir)
    _seed_module().seed(ws)

    assert (ws / "specs" / "telraam.md").is_file()
    assert (ws / "specs" / "calendars.md").is_file()
    assert (ws / "sql" / "fietsers.sql").is_file()
    assert (ws / "reference" / "fietsers_reference.py").is_file()
    assert (ws / "reference" / "parkeren_reference.py").is_file()


def test_fietsers_reference_tool_writes_answers(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "implement_agent", paths.AGENTS / "implement" / "agent.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)

    ws = tmp_path / "ws"
    _seed_module().seed(ws)
    shutil.copytree(paths.DATA, ws / "data")
    (ws / "input").mkdir()
    (ws / "output").mkdir()

    import json
    from factory.answers import score

    expected = json.loads((paths.PRODUCTS / "fietsers" / "answers.json").read_text())
    out = mod.fietsers_reference_tool(ws)()
    assert (ws / "output" / "answers.json").is_file()
    got = json.loads(out)
    assert all(v == 1.0 for v in score(got, expected).values())


def test_parkeren_reference_tool_writes_answers(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "implement_agent", paths.AGENTS / "implement" / "agent.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)

    ws = tmp_path / "ws"
    _seed_module().seed(ws)
    shutil.copytree(paths.DATA, ws / "data")
    (ws / "input").mkdir()
    (ws / "output").mkdir()
    (ws / "input" / "issue.md").write_text((paths.PRODUCTS / "parkeren" / "issue.md").read_text())

    import json
    from factory.answers import score

    expected = json.loads((paths.PRODUCTS / "parkeren" / "answers.json").read_text())
    out = mod.parkeren_reference_tool(ws)()
    assert not out.startswith("error")
    got = json.loads(out)
    assert all(v == 1.0 for v in score(got, expected).values())


def test_implement_build_seeds_workspace(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    spec = importlib.util.spec_from_file_location(
        "implement_agent", paths.AGENTS / "implement" / "agent.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)

    ws = tmp_path / "ws"
    shutil.copytree(paths.DATA, ws / "data")
    (ws / "input").mkdir()
    (ws / "output").mkdir()
    mod.build(ws)
    assert (ws / "specs" / "telraam.md").is_file()
    assert (ws / "reference" / "fietsers_reference.py").is_file()