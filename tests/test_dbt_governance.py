"""Committed dbt project rebuilds and matches fietsers/parkeren oracles."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from factory import answers, competition, paths, workspace
from factory.buurten_reference import compute_buurten_answers
from factory.fietsers_reference import compute_fietsers_answers
from factory.meldingen_reference import compute_meldingen_answers
from factory.parkeren_reference import compute_parkeren_answers


def _rebuild_in_workspace(product: str, tmp_path: Path) -> Path:
    run_dir = tmp_path / "run"
    ws = workspace.create(run_dir)
    shutil.copytree(paths.DATA, ws / "data", dirs_exist_ok=True)
    from factory.dbt_publish import publish_dbt

    status = publish_dbt(ws, product)
    assert status.startswith("ok"), status
    rebuilt = tmp_path / "rebuilt"
    msg = competition.rebuild(ws / competition.DBT, rebuilt)
    assert msg.startswith("built"), msg
    return rebuilt


def test_dbt_fietsers_governance_matches_reference(tmp_path: Path) -> None:
    expected = compute_fietsers_answers(paths.DATA)
    rebuilt = _rebuild_in_workspace("fietsers", tmp_path)
    from_dbt = json.loads((rebuilt / "dbt_answers.json").read_text())
    share, _detail = competition.governance(rebuilt, expected)
    scored = answers.score(from_dbt, expected)
    assert all(v == 1.0 for v in scored.values()), scored
    assert share > 0.5


def test_dbt_parkeren_governance_matches_reference(tmp_path: Path) -> None:
    expected = compute_parkeren_answers(paths.DATA)
    rebuilt = _rebuild_in_workspace("parkeren", tmp_path)
    from_dbt = json.loads((rebuilt / "dbt_answers.json").read_text())
    share, _detail = competition.governance(rebuilt, expected)
    scored = answers.score(from_dbt, expected)
    assert all(v == 1.0 for v in scored.values()), scored
    assert share > 0.5


def test_dbt_meldingen_governance_matches_reference(tmp_path: Path) -> None:
    expected = compute_meldingen_answers(paths.DATA)
    rebuilt = _rebuild_in_workspace("meldingen", tmp_path)
    from_dbt = json.loads((rebuilt / "dbt_answers.json").read_text())
    share, _detail = competition.governance(rebuilt, expected)
    scored = answers.score(from_dbt, expected)
    assert all(v == 1.0 for v in scored.values()), scored
    assert share > 0.5


def test_dbt_buurten_governance_matches_reference(tmp_path: Path) -> None:
    expected = compute_buurten_answers(paths.DATA)
    rebuilt = _rebuild_in_workspace("buurten", tmp_path)
    from_dbt = json.loads((rebuilt / "dbt_answers.json").read_text())
    share, _detail = competition.governance(rebuilt, expected)
    scored = answers.score(from_dbt, expected)
    assert all(v == 1.0 for v in scored.values()), scored
    assert share > 0.5