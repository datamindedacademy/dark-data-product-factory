"""Meldingen line requests: reference answers match benchmark grading (no implement priming)."""

from __future__ import annotations

import math

from benchmark.core import Case
from benchmark.stages.line import request as line_request
from factory import paths
from leuven.meldingen_spec import meldingen_answers_for_issue

DATA = paths.DATA


def test_meldingen_line_zwerfvuil_2025_matches_case() -> None:
    case = Case.load(paths.CASES / "line" / "line-06-zwerfvuil-2025.yaml")
    issue = line_request(case)
    answers = meldingen_answers_for_issue(issue, DATA)
    expected = case.expected["grading"]["value"]
    assert math.isclose(answers["Q1"], expected, rel_tol=0.005, abs_tol=1e-9)