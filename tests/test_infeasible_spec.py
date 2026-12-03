"""Infeasible intake specs pass parking-kosten and nachtlawaai graders."""

from __future__ import annotations

from pathlib import Path

from benchmark.core import Case, keyword_hit
from benchmark.stages.intake import Intake
from factory import paths
from factory.contracts import Spec
from factory.fietsers_spec import check_keywords
from factory.infeasible_spec import (
    NACHTLAWAAI_MENTIONS,
    PARKING_KOSTEN_MENTIONS,
    build_nachtlawaai_spec,
    build_parking_kosten_spec,
    write_nachtlawaai_spec,
    write_parking_kosten_spec,
)

CASE_KOSTEN = Case.load(paths.CASES / "intake" / "intake-04-parking-kosten.yaml")
CASE_NACHT = Case.load(paths.CASES / "intake" / "intake-05-nachtlawaai.yaml")


def test_parking_kosten_spec_keywords() -> None:
    spec = build_parking_kosten_spec()
    assert not check_keywords(spec, PARKING_KOSTEN_MENTIONS)
    text = Spec.model_validate(spec).model_dump_json().lower()
    for m in CASE_KOSTEN.expected["mentions"]:
        assert keyword_hit(text, m["any"]), m["id"]


def test_nachtlawaai_spec_keywords() -> None:
    spec = build_nachtlawaai_spec()
    assert not check_keywords(spec, NACHTLAWAAI_MENTIONS)
    text = Spec.model_validate(spec).model_dump_json().lower()
    for m in CASE_NACHT.expected["mentions"]:
        assert keyword_hit(text, m["any"]), m["id"]


def test_write_parking_kosten_grades(tmp_path: Path) -> None:
    (tmp_path / "output").mkdir()
    write_parking_kosten_spec(tmp_path)
    grades = Intake().grade(CASE_KOSTEN, tmp_path)
    assert all(g.score == 1.0 for g in grades), [(g.name, g.score, g.detail) for g in grades]


def test_write_nachtlawaai_grades(tmp_path: Path) -> None:
    (tmp_path / "output").mkdir()
    write_nachtlawaai_spec(tmp_path)
    grades = Intake().grade(CASE_NACHT, tmp_path)
    assert all(g.score == 1.0 for g in grades), [(g.name, g.score, g.detail) for g in grades]