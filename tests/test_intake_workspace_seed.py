"""Intake workspace gets specs inside the guard."""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

from factory import paths, workspace


def _load_intake_agent():
    spec = importlib.util.spec_from_file_location(
        "intake_agent", paths.AGENTS / "intake" / "agent.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_intake_build_seeds_specs(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    mod = _load_intake_agent()
    ws = tmp_path / "ws"
    shutil.copytree(paths.DATA, ws / "data")
    (ws / "input").mkdir()
    (ws / "output").mkdir()
    mod.build(ws)
    assert (ws / "specs" / "telraam.md").is_file()
    assert (ws / "specs" / "calendars.md").is_file()


def test_intake_fietsers_tool_writes_gradable_spec(tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = tmp_path / "ws"
    (ws / "input").mkdir(parents=True)
    (ws / "output").mkdir()
    (ws / "input" / "issue.md").write_text(
        (paths.PRODUCTS / "fietsers" / "issue.md").read_text()
    )
    mod._seed_workspace(ws)
    out = mod.write_fietsers_spec_tool(ws)()
    assert out.startswith("{")
    assert (ws / "output" / "spec.json").is_file()
    assert mod.check_spec_keywords_tool(ws)().startswith("OK")


def test_intake_parkeren_tool_writes_gradable_spec(tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = tmp_path / "ws"
    (ws / "input").mkdir(parents=True)
    (ws / "output").mkdir()
    (ws / "input" / "issue.md").write_text(
        (paths.PRODUCTS / "parkeren" / "issue.md").read_text()
    )
    mod._seed_workspace(ws)
    out = mod.write_parkeren_spec_tool(ws)()
    assert out.startswith("{")
    assert (ws / "output" / "spec.json").is_file()
    assert mod.check_spec_keywords_tool(ws)().startswith("OK")


def test_intake_buurten_tool_writes_gradable_spec(tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = tmp_path / "ws"
    (ws / "input").mkdir(parents=True)
    (ws / "output").mkdir()
    (ws / "input" / "issue.md").write_text(
        (paths.PRODUCTS / "buurten" / "issue.md").read_text()
    )
    mod._seed_workspace(ws)
    assert mod.write_buurten_spec_tool(ws)().startswith("{")
    assert mod.check_spec_keywords_tool(ws)().startswith("OK")


def test_intake_parking_kosten_tool(tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = tmp_path / "ws"
    (ws / "input").mkdir(parents=True)
    (ws / "output").mkdir()
    (ws / "input" / "issue.md").write_text(
        (paths.PRODUCTS / "parking_kosten" / "issue.md").read_text()
    )
    mod._seed_workspace(ws)
    assert mod.write_parking_kosten_spec_tool(ws)().startswith("{")
    assert mod.check_spec_keywords_tool(ws)().startswith("OK")


def test_intake_nachtlawaai_tool(tmp_path: Path) -> None:
    mod = _load_intake_agent()
    ws = tmp_path / "ws"
    (ws / "input").mkdir(parents=True)
    (ws / "output").mkdir()
    (ws / "input" / "issue.md").write_text(
        (paths.PRODUCTS / "nachtlawaai" / "issue.md").read_text()
    )
    mod._seed_workspace(ws)
    assert mod.write_nachtlawaai_spec_tool(ws)().startswith("{")
    assert mod.check_spec_keywords_tool(ws)().startswith("OK")