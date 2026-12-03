"""Reference fietsers answers match the product benchmark oracle."""

from __future__ import annotations

import json
from pathlib import Path

from factory import answers

from factory.fietsers_reference import compute_fietsers_answers

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
EXPECTED = json.loads((ROOT / "benchmark" / "products" / "fietsers" / "answers.json").read_text())


def test_fietsers_reference_matches_product_oracle() -> None:
    got = compute_fietsers_answers(DATA)
    scored = answers.score(got, EXPECTED)
    assert all(v == 1.0 for v in scored.values()), scored