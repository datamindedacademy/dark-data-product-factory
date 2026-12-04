"""Meldingen reference matches product oracle."""

from __future__ import annotations

import json
from pathlib import Path

from factory import answers
from factory.meldingen_reference import compute_meldingen_answers

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
EXPECTED = json.loads((ROOT / "benchmark" / "products" / "meldingen" / "answers.json").read_text())


def test_meldingen_reference_matches_product_oracle() -> None:
    got = compute_meldingen_answers(DATA)
    scored = answers.score(got, EXPECTED)
    assert all(v == 1.0 for v in scored.values()), scored