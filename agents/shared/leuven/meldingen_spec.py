"""Build a Spec for meldingen / citizen-reports practice product."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_MELDINGEN_CORE = (
    "From meldingen: exclude kanaal = wijkploeg (crew self-logging — specs/citizen-reports.md). "
    "Buurt = CD_SECTOR (Statbel sector). Deduplicate same problem: same categorie and CD_SECTOR, "
    "keep only the first resident report; later ones within 3 days are the same problem. "
    "Time to solve uses crew working days (specs/calendars.md): Mon–Fri minus public holidays and "
    "11 July; report day excluded, solve day included."
)

MELDINGEN_MENTIONS = [
    {"id": "wijkploeg", "any": ["wijkploeg", "exclude", "not crew"]},
    {"id": "dedup", "any": ["3 day", "3 days", "dedup", "first resident", "same problem"]},
    {"id": "crew_days", "any": ["crew working", "11 july", "11 juli", "resolution"]},
]


def is_meldingen_issue(issue_text: str) -> bool:
    t = issue_text.lower()
    return "melding" in t and "q1" in t and "q2" in t and "q3" in t and "zwerfvuil" in t


def is_meldingen_line_issue(issue_text: str) -> bool:
    if is_meldingen_issue(issue_text):
        return False
    t = issue_text.lower()
    return "melding" in t and (
        "zwerfvuil" in t or "verlichting" in t or "crew-werkdagen" in t or "crew werkdagen" in t
    )


def is_meldingen_related(issue_text: str) -> bool:
    return is_meldingen_issue(issue_text) or is_meldingen_line_issue(issue_text)


def line_mentions_for_issue(issue_text: str) -> list[dict]:
    """Mention groups the line meldingen spec should satisfy for check_spec_keywords."""
    t = issue_text.lower()
    out = [MELDINGEN_MENTIONS[0]]
    if "verlichting" in t:
        out.append(MELDINGEN_MENTIONS[1])
    if "crew-werkdagen" in t or "crew werkdagen" in t or ("gemiddeld" in t and "verlichting" in t):
        out.append(MELDINGEN_MENTIONS[2])
    return out


def _parse_questions(issue_text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for m in re.finditer(r"\*\*(Q\d+)\*\*\s+(.+)", issue_text):
        found[m.group(1)] = m.group(2).strip()
    return found


def build_meldingen_spec(issue_text: str) -> dict[str, Any]:
    qs = _parse_questions(issue_text)
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": qs.get(
                    "Q1",
                    "Hoeveel meldingen van bewoners over zwerfvuil waren er in 2025?",
                ),
                "answer_format": "map meldingen -> count",
                "definition": _MELDINGEN_CORE + " Count resident zwerfvuil reports with year(gemeld_op)=2025.",
            },
            {
                "id": "Q2",
                "question": qs.get(
                    "Q2",
                    "Hoeveel unieke verlichtingsproblemen meldden bewoners in 2024?",
                ),
                "answer_format": "map problemen -> count",
                "definition": _MELDINGEN_CORE
                + " categorie = verlichting, year(gemeld_op)=2024, after deduplication.",
            },
            {
                "id": "Q3",
                "question": qs.get(
                    "Q3",
                    "Hoeveel crew-werkdagen duurde het gemiddeld om verlichtingsmeldingen van bewoners "
                    "in 2024 op te lossen?",
                ),
                "answer_format": "map dagen -> mean crew working days",
                "definition": _MELDINGEN_CORE
                + " Mean crew working days from gemeld_op to opgelost_op for solved resident "
                "verlichting in 2024.",
            },
        ],
        "assumptions": [],
        "open_questions": [],
        "reason": "",
    }


def build_meldingen_line_spec(issue_text: str) -> dict[str, Any]:
    qs = _parse_questions(issue_text)
    q1 = qs.get("Q1", issue_text.strip().split("\n")[-1])
    t = q1.lower()
    if "zwerfvuil" in t:
        definition = _MELDINGEN_CORE + " Count resident zwerfvuil reports with year(gemeld_op)=2025."
    elif "crew-werkdagen" in t or "crew werkdagen" in t or ("gemiddeld" in t and "verlichting" in t):
        definition = (
            _MELDINGEN_CORE
            + " Mean crew working days from gemeld_op to opgelost_op for solved resident "
            "verlichting in 2024."
        )
    elif "verlichting" in t:
        definition = (
            _MELDINGEN_CORE + " categorie = verlichting, year(gemeld_op)=2024, after deduplication."
        )
    else:
        definition = _MELDINGEN_CORE
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": q1,
                "answer_format": "number",
                "definition": definition,
            }
        ],
        "assumptions": [],
        "open_questions": [],
        "reason": "",
    }


def write_meldingen_line_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    spec = build_meldingen_line_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec


def meldingen_answers_for_issue(issue_text: str, data_dir: Path) -> dict[str, Any]:
    """Map reference meldingen answers to the shape in the issue's Answers template."""
    from factory.answers import template
    from leuven.meldingen_reference import compute_meldingen_answers

    full = compute_meldingen_answers(data_dir)
    if is_meldingen_issue(issue_text):
        return full
    t = issue_text.lower()
    if "zwerfvuil" in t and "2025" in t:
        return {"Q1": full["Q1"]["meldingen"]}
    if (
        "crew-werkdagen" in t
        or "crew werkdagen" in t
        or ("gemiddeld" in t and "verlichting" in t)
    ):
        return {"Q1": full["Q3"]["dagen"]}
    if "verlichting" in t:
        return {"Q1": full["Q2"]["problemen"]}
    tpl = template(issue_text)
    if tpl:
        raise ValueError(
            "issue has an Answers template but does not match a known meldingen line pattern "
            f"(keys: {sorted(tpl)}); cannot reshape reference answers"
        )
    raise ValueError("issue is not a meldingen practice or line request")


def write_meldingen_answers_for_issue(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    answers = meldingen_answers_for_issue(issue, workspace / "data")
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
    return answers


def write_meldingen_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    if is_meldingen_line_issue(issue):
        return write_meldingen_line_spec(workspace)
    spec = build_meldingen_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec