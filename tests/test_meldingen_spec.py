"""Meldingen spec builder passes intake-06 grader keywords."""

from __future__ import annotations

from pathlib import Path

from benchmark.core import Case, keyword_hit
from benchmark.stages.intake import Intake
from factory import paths
from factory.contracts import Spec
from factory.fietsers_spec import check_keywords
from benchmark.stages.line import request as line_request
from factory.meldingen_spec import (
    MELDINGEN_MENTIONS,
    build_meldingen_line_spec,
    build_meldingen_spec,
    meldingen_answers_for_issue,
    write_meldingen_spec,
)

ISSUE = (paths.PRODUCTS / "meldingen" / "issue.md").read_text()
CASE = Case.load(paths.CASES / "intake" / "intake-06-meldingen.yaml")


def test_build_meldingen_spec_keywords() -> None:
    spec = build_meldingen_spec(ISSUE)
    assert spec["status"] == "ready"
    assert not check_keywords(spec, MELDINGEN_MENTIONS)
    text = Spec.model_validate(spec).model_dump_json().lower()
    for m in CASE.expected["mentions"]:
        assert keyword_hit(text, m["any"]), m["id"]


def test_write_meldingen_spec_grades_like_intake_06(tmp_path: Path) -> None:
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(ISSUE)
    write_meldingen_spec(tmp_path)
    grades = Intake().grade(CASE, tmp_path)
    assert all(g.score == 1.0 for g in grades), [(g.name, g.score, g.detail) for g in grades]


def test_meldingen_line_spec_and_answers_match_line_cases() -> None:
    data = paths.DATA
    for case_id, field in (
        ("line-06-zwerfvuil-2025", "value"),
        ("line-07-verlichting-crew-dagen", "value"),
    ):
        case = Case.load(paths.CASES / "line" / f"{case_id}.yaml")
        issue = line_request(case)
        spec = build_meldingen_line_spec(issue)
        assert spec["status"] == "ready"
        assert len(spec["questions"]) == 1
        text = Spec.model_validate(spec).model_dump_json().lower()
        assert keyword_hit(text, ["wijkploeg"])
        answers = meldingen_answers_for_issue(issue, data)
        expected = case.expected["grading"][field]
        assert answers["Q1"] == expected or abs(answers["Q1"] - expected) / max(abs(expected), 1e-9) < 1e-9