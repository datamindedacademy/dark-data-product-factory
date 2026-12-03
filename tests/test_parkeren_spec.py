"""Parkeren spec builder passes intake-02 grader keywords."""

from __future__ import annotations

from pathlib import Path

from benchmark.core import Case, keyword_hit
from benchmark.stages.intake import Intake
from factory import paths
from factory.contracts import Spec
from factory.fietsers_spec import check_keywords
from factory.parkeren_spec import PARKEREN_MENTIONS, build_parkeren_spec, write_parkeren_spec

ISSUE = (paths.PRODUCTS / "parkeren" / "issue.md").read_text()
CASE = Case.load(paths.CASES / "intake" / "intake-02-parkeren.yaml")


def test_build_parkeren_spec_keywords() -> None:
    spec = build_parkeren_spec(ISSUE)
    assert spec["status"] == "ready"
    assert not check_keywords(spec, PARKEREN_MENTIONS)
    text = Spec.model_validate(spec).model_dump_json().lower()
    for m in CASE.expected["mentions"]:
        assert keyword_hit(text, m["any"]), m["id"]


def test_write_parkeren_spec_grades_like_intake_02(tmp_path: Path) -> None:
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(ISSUE)
    write_parkeren_spec(tmp_path)
    grades = Intake().grade(CASE, tmp_path)
    assert all(g.score == 1.0 for g in grades), [(g.name, g.score, g.detail) for g in grades]