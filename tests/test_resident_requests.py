"""specs/resident-requests.md enforcement helpers."""

from __future__ import annotations

from factory import paths
from factory.buurten_spec import build_buurten_spec
from factory.resident_requests import spec_has_single_answer_per_question, spec_mentions_full_municipality


def test_buurten_q2_mentions_full_municipality() -> None:
    issue = (paths.PRODUCTS / "buurten" / "issue.md").read_text()
    spec = build_buurten_spec(issue)
    blob = spec["questions"][1]["definition"]
    assert spec_mentions_full_municipality(blob)
    assert spec_has_single_answer_per_question(spec)