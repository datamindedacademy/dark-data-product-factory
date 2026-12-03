"""Buurten spec builder passes intake-03 grader keywords."""

from __future__ import annotations

from pathlib import Path

from benchmark.core import Case, keyword_hit
from benchmark.stages.intake import Intake
from factory import paths
from factory.contracts import Spec
from factory.buurten_spec import BUURTEN_MENTIONS, build_buurten_spec, write_buurten_spec
from factory.fietsers_spec import check_keywords

ISSUE = (paths.PRODUCTS / "buurten" / "issue.md").read_text()
CASE = Case.load(paths.CASES / "intake" / "intake-03-buurten.yaml")


def test_build_buurten_spec_keywords() -> None:
    spec = build_buurten_spec(ISSUE)
    assert spec["status"] == "ready"
    missing = check_keywords(spec, BUURTEN_MENTIONS)
    assert not missing, missing
    text = Spec.model_validate(spec).model_dump_json().lower()
    for m in CASE.expected["mentions"]:
        assert keyword_hit(text, m["any"]), m["id"]


def test_write_buurten_spec_grades_like_intake_03(tmp_path: Path) -> None:
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(ISSUE)
    write_buurten_spec(tmp_path)
    grades = Intake().grade(CASE, tmp_path)
    assert all(g.score == 1.0 for g in grades), [(g.name, g.score, g.detail) for g in grades]