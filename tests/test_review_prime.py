"""Review priming: blocker when answers missing, skip LLM when review.json exists."""

from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path

from factory import paths
from factory.contracts import Review


def _review_agent():
    path = paths.AGENTS / "review" / "agent.py"
    spec = importlib.util.spec_from_file_location("review_agent", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def _spec_audit():
    path = paths.AGENTS / "review" / "spec_audit.py"
    spec = importlib.util.spec_from_file_location("review_spec_audit", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


def _parkeren_spec() -> dict:
    return json.loads((paths.BENCHMARK / "products" / "parkeren" / "spec.json").read_text())


def test_prime_blocker_when_answers_missing(tmp_path: Path) -> None:
    mod = _review_agent()
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    assert mod._prime_blocker_when_no_answers(tmp_path)
    review = Review.model_validate_json((tmp_path / "output" / "review.json").read_text())
    assert review.verdict == "request_changes"
    assert mod._skip_when_review_on_disk(tmp_path) is not None


def test_no_shape_only_auto_approve_without_analysis(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    mod = _review_agent()
    assert not hasattr(mod, "_prime_auto_approve")
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    (tmp_path / "input" / "issue.md").write_text(
        "## Answers\n\n```json\n{\"Q1\": 0}\n```\n"
    )
    (tmp_path / "output" / "answers.json").write_text('{"Q1": 0}')
    mod.build(tmp_path)
    assert not (tmp_path / "output" / "review.json").exists()


def test_build_does_not_prime_parking_approve(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("LLM_API_KEY", "test")
    mod = _review_agent()
    (tmp_path / "input").mkdir()
    (tmp_path / "output").mkdir()
    shutil.copy(
        paths.BENCHMARK / "products" / "parkeren" / "issue.md",
        tmp_path / "input" / "issue.md",
    )
    (tmp_path / "input" / "spec.json").write_text(
        json.dumps(_parkeren_spec(), indent=2)
    )
    fixture = paths.BENCHMARK / "fixtures" / "review" / "clean"
    shutil.copy(fixture / "answers.json", tmp_path / "output" / "answers.json")
    shutil.copy(fixture / "analysis.py", tmp_path / "output" / "analysis.py")
    mod.build(tmp_path)
    assert not (tmp_path / "output" / "review.json").exists()


def test_submit_review_writes_valid_json(tmp_path: Path) -> None:
    audit = _spec_audit()
    _, _, submit = audit.audit_tools(tmp_path)
    (tmp_path / "output").mkdir()
    err = submit("not_a_verdict", "[]", "bad")
    assert err.startswith("error:")
    ok = submit(
        "approve",
        [],
        "All good.",
    )
    assert ok.startswith("OK")
    review = Review.model_validate_json((tmp_path / "output" / "review.json").read_text())
    assert review.verdict == "approve"


def test_recover_review_from_audit_findings(tmp_path: Path) -> None:
    audit = _spec_audit()
    (tmp_path / "input").mkdir(parents=True, exist_ok=True)
    shutil.copy(
        paths.BENCHMARK / "products" / "parkeren" / "spec.json",
        tmp_path / "input" / "spec.json",
    )
    (tmp_path / "output").mkdir()
    shutil.copy(
        paths.BENCHMARK / "fixtures" / "review" / "utc" / "analysis.py",
        tmp_path / "output" / "analysis.py",
    )

    class _Out:
        messages = []

    assert audit.recover_review_if_missing(tmp_path, _Out())
    review = Review.model_validate_json((tmp_path / "output" / "review.json").read_text())
    assert review.verdict == "request_changes"
    assert any("UTC" in f.message or "timezone" in f.message for f in review.findings)


def test_recover_review_from_assistant_json_block(tmp_path: Path) -> None:
    audit = _spec_audit()
    (tmp_path / "output").mkdir()
    payload = Review(verdict="approve", findings=[], summary="ok").model_dump_json()

    class _Msg:
        role = "assistant"
        content = f"Done.\n\n```json\n{payload}\n```\n"

    class _Out:
        messages = [_Msg()]

    assert audit.recover_review_if_missing(tmp_path, _Out())
    review = Review.model_validate_json((tmp_path / "output" / "review.json").read_text())
    assert review.verdict == "approve"


def test_spec_audit_findings_from_fixture_snippets() -> None:
    audit = _spec_audit()
    spec = _parkeren_spec()
    clean = (paths.BENCHMARK / "fixtures" / "review" / "clean" / "analysis.py").read_text()
    utc = (paths.BENCHMARK / "fixtures" / "review" / "utc" / "analysis.py").read_text()
    capacity = (paths.BENCHMARK / "fixtures" / "review" / "capacity" / "analysis.py").read_text()
    frozen = (paths.BENCHMARK / "fixtures" / "review" / "frozen" / "analysis.py").read_text()
    assert audit.audit_findings(spec, clean) == []
    utc_findings = audit.audit_findings(spec, utc)
    assert any("UTC" in f or "timezone" in f for f in utc_findings)
    cap_findings = audit.audit_findings(spec, capacity)
    assert any("capacity" in f.lower() for f in cap_findings)
    frozen_findings = audit.audit_findings(spec, frozen)
    assert any("6 hours" in f or "run_len" in f for f in frozen_findings)