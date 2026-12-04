"""Implement check_answers requires analysis code, not shape-only answers."""

from __future__ import annotations

import importlib.util

from factory import paths


def _implement_agent():
    path = paths.AGENTS / "implement" / "agent.py"
    spec = importlib.util.spec_from_file_location("implement_agent", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_check_answers_rejects_shape_only_without_analysis(tmp_path) -> None:
    mod = _implement_agent()
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    (tmp_path / "output" / "answers.json").write_text('{"Q1": 0}')
    out = mod.check_answers_tool(tmp_path)()
    assert "analysis.py or output/analysis.sql is missing" in out
    assert "OK" not in out


def test_check_answers_ok_with_analysis_and_valid_shape(tmp_path) -> None:
    mod = _implement_agent()
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    (tmp_path / "output" / "answers.json").write_text('{"Q1": 1}')
    (tmp_path / "output" / "analysis.py").write_text(
        "import duckdb\ncon = duckdb.connect()\ncon.execute(\"select 1 from read_csv('data/x.csv')\")\n"
    )
    assert mod.check_answers_tool(tmp_path)().startswith("OK")


def test_check_answers_rejects_oracle_import_in_analysis(tmp_path) -> None:
    mod = _implement_agent()
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    (tmp_path / "output" / "answers.json").write_text('{"Q1": 0}')
    (tmp_path / "output" / "analysis.py").write_text("import reference.fietsers_reference\n")
    out = mod.check_answers_tool(tmp_path)()
    assert "reference" in out.lower() or "data/" in out


def test_check_answers_accepts_analysis_sql(tmp_path) -> None:
    mod = _implement_agent()
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    (tmp_path / "output" / "answers.json").write_text('{"Q1": 2}')
    (tmp_path / "output" / "analysis.sql").write_text("select 1;\n")
    assert mod.check_answers_tool(tmp_path)().startswith("OK")