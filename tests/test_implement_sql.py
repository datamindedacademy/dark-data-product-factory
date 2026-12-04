"""Implement SQL templates + fragments match product answers (oracles in tests only)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from factory import answers, paths


def _answer_sql():
    path = paths.AGENTS / "implement" / "answer_sql.py"
    spec = importlib.util.spec_from_file_location("answer_sql", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def _sql_fragments():
    path = paths.AGENTS / "implement" / "sql_fragments.py"
    spec = importlib.util.spec_from_file_location("sql_fragments", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_sql_fragments_contain_holidays_and_brussels() -> None:
    sf = _sql_fragments()
    hol = sf.public_holidays_2025_sql()
    assert "2025-01-01" in hol
    ts = sf.telraam_local_time("u.date")
    assert "Europe/Brussels" in ts
    pred = sf.gewone_werkdag_sql("d")
    assert "dayofweek" in pred and "2025-12-25" in pred


def test_implement_sql_matches_products() -> None:
    asql = _answer_sql()
    cases = (
        ("fietsers", asql.compute_fietsers_answers),
        ("parkeren", asql.compute_parkeren_answers),
        ("buurten", asql.compute_buurten_answers),
        ("meldingen", asql.compute_meldingen_answers),
    )
    for name, fn in cases:
        expected = json.loads((paths.PRODUCTS / name / "answers.json").read_text())
        got = fn(paths.DATA)
        scored = answers.score(got, expected)
        assert all(v == 1.0 for v in scored.values()), (name, scored)