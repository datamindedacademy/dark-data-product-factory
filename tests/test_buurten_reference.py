"""Buurten reference matches product oracle and line-02 sectors."""

from __future__ import annotations

import json
from pathlib import Path

from factory import answers
from factory.buurten_reference import compute_buurten_answers, residents_on

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
EXPECTED = json.loads((ROOT / "benchmark" / "products" / "buurten" / "answers.json").read_text())


def test_buurten_reference_matches_product_oracle() -> None:
    got = compute_buurten_answers(DATA)
    scored = answers.score(got, EXPECTED)
    assert all(v == 1.0 for v in scored.values()), scored


def test_line_02_two_buurten() -> None:
    assert residents_on(DATA, "REDINGEN") == 1484
    assert residents_on(DATA, "SINT-MAARTENSDAL") == 1392