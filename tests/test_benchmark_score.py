"""Local factory score: auto-discovered team benchmark cases."""

from __future__ import annotations

import json
from pathlib import Path

from factory import competition, paths


def test_benchmark_grade_inputs_empty_when_no_team_cases(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(competition, "team_benchmark_case_paths", lambda: [])
    monkeypatch.setattr(competition, "ORG_BASELINE_SCORES", tmp_path / "missing.json")
    cases, baseline = competition.benchmark_grade_inputs(None, None)
    assert cases is None and baseline is None


def test_benchmark_grade_inputs_from_discovery(monkeypatch, tmp_path: Path) -> None:
    case = paths.CASES / "line" / "line-01-gemeentestraat.yaml"
    rel = str(case.relative_to(paths.ROOT))
    monkeypatch.setattr(competition, "team_benchmark_case_paths", lambda: [case])
    baseline_path = tmp_path / "org-baseline-scores.json"
    baseline_path.write_text(json.dumps({rel: 0.5, "other.yaml": 1.0}))
    monkeypatch.setattr(competition, "ORG_BASELINE_SCORES", baseline_path)

    cases, baseline = competition.benchmark_grade_inputs(None, None)
    assert cases is not None and rel in cases
    assert cases[rel][0] is True
    assert baseline == {rel: 0.5}

    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "answers.json").write_text("{}")
    (sub / "runs").mkdir()
    right = tmp_path / "right.json"
    right.write_text('{"Q1": 1}')
    s = competition.score(sub, right, cases=cases, baseline=baseline)
    assert s["points"]["benchmark"] > 0


def test_score_benchmark_zero_without_cases(tmp_path: Path) -> None:
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "answers.json").write_text("{}")
    (sub / "runs").mkdir()
    right = tmp_path / "right.json"
    right.write_text('{"Q1": 1}')
    s = competition.score(sub, right, cases=None)
    assert s["points"]["benchmark"] == 0