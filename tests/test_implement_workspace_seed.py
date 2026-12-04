"""Implement workspace gets specs and SQL templates inside the guard."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from factory import paths, workspace


def _seed_module():
    spec = importlib.util.spec_from_file_location(
        "workspace_seed", paths.AGENTS / "implement" / "workspace_seed.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_implement_seed_copies_specs_and_sql(tmp_path: Path) -> None:
    run_dir = tmp_path / "run"
    ws = workspace.create(run_dir)
    _seed_module().seed(ws)

    assert (ws / "specs" / "telraam.md").is_file()
    assert (ws / "specs" / "calendars.md").is_file()
    assert (ws / "sql" / "fietsers.sql").is_file()
    assert (ws / "sql" / "parkeren.sql").is_file()
    assert not (ws / "reference").exists()


def test_implement_build_seeds_workspace(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    spec = importlib.util.spec_from_file_location(
        "implement_agent", paths.AGENTS / "implement" / "agent.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)

    ws = tmp_path / "ws"
    (ws / "data").mkdir(parents=True)
    (ws / "input").mkdir()
    (ws / "output").mkdir()
    mod.build(ws)
    assert (ws / "specs" / "telraam.md").is_file()
    assert (ws / "sql" / "meldingen.sql").is_file()
    assert not (ws / "reference").exists()
    assert not (ws / "output" / "answers.json").exists()


def test_fragment_tools_callable(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    spec = importlib.util.spec_from_file_location(
        "implement_agent", paths.AGENTS / "implement" / "agent.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    t_local, t_hol, t_gewone, t_crew = mod.sql_fragment_tools()
    assert "Europe/Brussels" in t_local("x")
    assert "DATE" in t_hol()
    assert "dayofweek" in t_gewone("d")
    assert "11 July" in t_crew()