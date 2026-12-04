"""Line benchmark priming: spec + answers match reference for line-01..05."""

from __future__ import annotations

import math

from benchmark.core import Case, keyword_hit
from benchmark.stages.line import request as line_request
from factory import paths
from factory.buurten_spec import (
    build_buurten_line_spec,
    buurten_answers_for_issue,
    line_mentions_for_issue as buurten_line_mentions,
)
from factory.contracts import Spec
from factory.fietsers_spec import (
    build_fietsers_line_spec,
    check_keywords,
    fietsers_answers_for_issue,
    line_mentions_for_issue as fietsers_line_mentions,
)
from factory.parkeren_spec import (
    build_parkeren_line_spec,
    line_mentions_for_issue as parkeren_line_mentions,
    parkeren_answers_for_issue,
)

DATA = paths.DATA


def _assert_answer_close(got: float, expected: float) -> None:
    assert math.isclose(got, expected, rel_tol=0.005, abs_tol=1e-9)


def test_line_01_03_05_fietsers_priming() -> None:
    for case_id in (
        "line-01-gemeentestraat",
        "line-03-diestsesteenweg",
        "line-05-brusselsestraat-droog",
    ):
        case = Case.load(paths.CASES / "line" / f"{case_id}.yaml")
        issue = line_request(case)
        spec = build_fietsers_line_spec(issue)
        assert spec["status"] == "ready"
        assert len(spec["questions"]) == 1
        text = Spec.model_validate(spec).model_dump_json().lower()
        for m in fietsers_line_mentions(issue):
            assert keyword_hit(text, m["any"]), m["id"]
        assert not check_keywords(spec, fietsers_line_mentions(issue))
        answers = fietsers_answers_for_issue(issue, DATA)
        _assert_answer_close(answers["Q1"], case.expected["grading"]["value"])


def test_line_02_buurten_priming() -> None:
    case = Case.load(paths.CASES / "line" / "line-02-twee-buurten.yaml")
    issue = line_request(case)
    spec = build_buurten_line_spec(issue)
    assert spec["status"] == "ready"
    assert len(spec["questions"]) == 1
    text = Spec.model_validate(spec).model_dump_json().lower()
    assert keyword_hit(text, buurten_line_mentions(issue)[0]["any"])
    answers = buurten_answers_for_issue(issue, DATA)
    assert answers["Q1"] == case.expected["grading"]["values"]


def test_line_04_parkeren_priming() -> None:
    case = Case.load(paths.CASES / "line" / "line-04-bruul-vol.yaml")
    issue = line_request(case)
    spec = build_parkeren_line_spec(issue)
    assert spec["status"] == "ready"
    assert len(spec["questions"]) == 1
    text = Spec.model_validate(spec).model_dump_json().lower()
    for m in parkeren_line_mentions(issue):
        assert keyword_hit(text, m["any"]), m["id"]
    answers = parkeren_answers_for_issue(issue, DATA)
    assert answers["Q1"] == case.expected["grading"]["value"]