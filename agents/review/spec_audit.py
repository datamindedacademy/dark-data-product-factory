"""Spec-driven checks on analysis code. No oracle or reference answer access."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
_ORACLE_IN_CODE = re.compile(
    r"reference/|_reference|benchmark/products|read_(?:json|csv)[^\n]*answers\.json",
    re.IGNORECASE,
)

_JSON_FENCE = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)


def _definitions_blob(spec: dict) -> str:
    return " ".join(str(q.get("definition", "")) for q in spec.get("questions", []))


def audit_findings(spec: dict, code: str) -> list[str]:
    """Findings from spec question definitions vs analysis source text."""
    defs = _definitions_blob(spec)
    findings: list[str] = []

    if _ORACLE_IN_CODE.search(code):
        findings.append(
            "Analysis must not import reference scripts or read benchmark answers.json — "
            "compute from data/ only."
        )

    if "UTC" in defs and "Europe/Brussels" in defs:
        if re.search(r"tijdstip::timestamp\s+as\s+lt", code, re.IGNORECASE):
            findings.append(
                "Parking tijdstip is UTC; code casts tijdstip::timestamp as local time without "
                "timezone('Europe/Brussels', timezone('UTC', ...))."
            )

    if "parking_capaciteit" in defs:
        if re.search(r"/\s*p\.capaciteit", code) or re.search(
            r"/\s*parkings\.capaciteit", code, re.IGNORECASE
        ):
            findings.append(
                "Occupancy uses parkings.capaciteit; spec requires capacity from "
                "parking_capaciteit with geldig_vanaf for that day."
            )

    if "6 hours" in defs and "run_len" in code.lower():
        if not re.search(r"run_len\s*<=\s*6", code):
            findings.append(
                "Frozen feed: when vrije_plaatsen is unchanged for more than 6 hours, drop those "
                "hours (filter with run_len <= 6 before aggregating)."
            )

    return findings


def _audit_workspace(workspace: Path) -> str:
    """Compare output/analysis.py to rules in input/spec.json. Returns OK or a finding list."""
    spec_path = workspace / "input" / "spec.json"
    analysis_path = workspace / "output" / "analysis.py"
    if not spec_path.is_file():
        return "error: input/spec.json is missing"
    if not analysis_path.is_file():
        return "OK — no output/analysis.py to audit"
    spec = json.loads(spec_path.read_text())
    findings = audit_findings(spec, analysis_path.read_text())
    if not findings:
        return "OK — analysis matches spec rules checked from question definitions"
    return "Findings:\n" + "\n".join(f"- {f}" for f in findings)


def _verify_workspace(workspace: Path) -> str:
    """Rerun output/analysis.py and see if answers.json changes (no ground-truth compare)."""
    analysis_path = workspace / "output" / "analysis.py"
    answers_path = workspace / "output" / "answers.json"
    if not analysis_path.is_file():
        return "OK — no output/analysis.py"
    code = analysis_path.read_text()
    if "answers.json" not in code:
        return (
            "Note: analysis.py does not appear to write output/answers.json — "
            "cannot verify code matches delivered answers by rerun."
        )
    if not answers_path.is_file():
        return "error: output/answers.json is missing"

    before = answers_path.read_bytes()
    proc = subprocess.run(
        ["python", "output/analysis.py"],
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if proc.returncode != 0:
        tail = (proc.stdout or "") + (proc.stderr or "")
        return f"error: analysis.py exited {proc.returncode}\n{tail[-4000:]}"

    if not answers_path.is_file():
        return "error: analysis.py ran but output/answers.json is missing afterward"

    after = answers_path.read_bytes()
    if before == after:
        return "OK — rerun of analysis.py left output/answers.json unchanged"
    try:
        b = json.loads(before)
        a = json.loads(after)
    except json.JSONDecodeError:
        return "request_changes — rerun of analysis.py changed answers.json (invalid JSON before/after)"
    if b == a:
        return "OK — rerun of analysis.py rewrote answers.json with identical content"
    return (
        "request_changes — delivered answers.json does not match what analysis.py produces when run; "
        "answers may be stale or edited by hand."
    )


def write_review(workspace: Path, review: Any) -> None:
    from factory.contracts import Review

    path = workspace / "output" / "review.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(review, Review):
        data = review
    else:
        data = Review.model_validate(review)
    path.write_text(data.model_dump_json(indent=2))


def parse_review_from_run_output(run_out: Any) -> Any | None:
    """Extract a Review-shaped dict from assistant messages (recovery when submit_review was not called)."""
    from factory.contracts import Review

    texts: list[str] = []
    for m in run_out.messages or []:
        if getattr(m, "role", None) != "assistant":
            continue
        content = m.content
        if isinstance(content, str) and content.strip():
            texts.append(content)
    for text in reversed(texts):
        for raw in _JSON_FENCE.findall(text):
            try:
                return Review.model_validate_json(raw)
            except Exception:
                continue
        start = text.find("{")
        if start >= 0:
            try:
                return Review.model_validate_json(text[start:])
            except Exception:
                pass
    return None


def recover_review_if_missing(workspace: Path, run_out: Any) -> bool:
    """Write review.json when the model did not submit. Returns True if a file was written."""
    from factory.contracts import Finding, Review

    path = workspace / "output" / "review.json"
    if path.is_file():
        try:
            Review.model_validate_json(path.read_text())
            return False
        except Exception:
            pass

    spec_path = workspace / "input" / "spec.json"
    analysis_path = workspace / "output" / "analysis.py"
    if spec_path.is_file() and analysis_path.is_file():
        spec = json.loads(spec_path.read_text())
        messages = audit_findings(spec, analysis_path.read_text())
        if messages:
            write_review(
                workspace,
                Review(
                    verdict="request_changes",
                    findings=[
                        Finding(question="", severity="major", message=m) for m in messages
                    ],
                    summary="Spec audit found rule violations in analysis.py.",
                ),
            )
            return True

    parsed = parse_review_from_run_output(run_out)
    if parsed is not None:
        write_review(workspace, parsed)
        return True

    write_review(
        workspace,
        Review(
            verdict="request_changes",
            findings=[
                Finding(
                    question="",
                    severity="blocker",
                    message="Review did not submit output/review.json; call submit_review before finishing.",
                )
            ],
            summary="Agent did not deliver review.json.",
        ),
    )
    return True


def audit_tools(workspace: Path):
    def audit_analysis_against_spec() -> str:
        """Check output/analysis.py against rules in input/spec.json question definitions."""
        return _audit_workspace(workspace)

    def verify_answers_from_code() -> str:
        """Rerun output/analysis.py and compare to on-disk output/answers.json (no oracle)."""
        return _verify_workspace(workspace)

    def submit_review(verdict: str, findings: list | str, summary: str) -> str:
        """Write output/review.json. Must be your last tool call; do not use save_file for the verdict."""
        from factory.contracts import Finding, Review

        try:
            if isinstance(findings, str):
                findings = json.loads(findings) if findings.strip() else []
            if not isinstance(findings, list):
                return "error: findings must be a JSON array or list"
            review = Review(
                verdict=verdict,
                findings=[Finding.model_validate(f) for f in findings],
                summary=summary,
            )
            write_review(workspace, review)
            return "OK — review submitted; stop."
        except Exception as exc:  # noqa: BLE001
            return f"error: {exc}"

    return audit_analysis_against_spec, verify_answers_from_code, submit_review