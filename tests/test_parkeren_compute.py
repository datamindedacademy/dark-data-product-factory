"""Reference parkeren answers match the product benchmark oracle."""

from __future__ import annotations

import json
from pathlib import Path

from factory import answers
from factory.parkeren_reference import compute_parkeren_answers

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw"
EXPECTED = json.loads((ROOT / "benchmark" / "products" / "parkeren" / "answers.json").read_text())


def test_parkeren_reference_matches_product_oracle() -> None:
    got = compute_parkeren_answers(DATA)
    scored = answers.score(got, EXPECTED)
    assert all(v == 1.0 for v in scored.values()), scored