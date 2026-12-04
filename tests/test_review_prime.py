"""Review priming: blocker when answers missing, skip LLM when review.json exists."""

from __future__ import annotations

import importlib.util
from pathlib import Path

from factory import paths
from factory.contracts import Review


def _review_agent():
    path = paths.AGENTS / "review" / "agent.py"
    spec = importlib.util.spec_from_file_location("review_agent", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_prime_blocker_when_answers_missing(tmp_path: Path) -> None:
    mod = _review_agent()
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    assert mod._prime_blocker_when_no_answers(tmp_path)
    review = Review.model_validate_json((tmp_path / "output" / "review.json").read_text())
    assert review.verdict == "request_changes"
    assert mod._skip_when_review_on_disk(tmp_path) is not None


def test_no_shape_only_auto_approve_without_analysis(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    mod = _review_agent()
    assert not hasattr(mod, "_prime_auto_approve")
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    (tmp_path / "output" / "answers.json").write_text('{"Q1": 0}')
    mod.build(tmp_path)
    assert not (tmp_path / "output" / "review.json").exists()


def test_parking_findings_from_fixture_snippets() -> None:
    mod = _review_agent()
    clean = (paths.BENCHMARK / "fixtures" / "review" / "clean" / "analysis.py").read_text()
    utc = (paths.BENCHMARK / "fixtures" / "review" / "utc" / "analysis.py").read_text()
    capacity = (paths.BENCHMARK / "fixtures" / "review" / "capacity" / "analysis.py").read_text()
    frozen = (paths.BENCHMARK / "fixtures" / "review" / "frozen" / "analysis.py").read_text()
    assert mod._parking_analysis_findings(clean) == []
    assert any("UTC" in f.message or "timezone" in f.message for f in mod._parking_analysis_findings(utc))
    assert any("capacity" in f.message.lower() for f in mod._parking_analysis_findings(capacity))
    assert any("6 hours" in f.message or "run_len" in f.message for f in mod._parking_analysis_findings(frozen))