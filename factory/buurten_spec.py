"""Build a Spec for the buurten practice product from specs/neighborhoods-residents.md."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_STATBEL = (
    "From bevolking_<year> (Statbel, per statistical sector; pipe separator, area in hm² with a decimal comma)."
)
_RESIDENTS = (
    " Bewoners = Statbel population plus student koten/kamer from the housing register "
    "(specs/student-rooms.md: one person per eligible room, not double-counting studios in Statbel)."
)

BUURTEN_MENTIONS = [
    {"id": "students", "any": ["koten", "kamer", "student"]},
    {"id": "zzzz", "any": ["zzzz", "niet te lokaliseren"]},
    {"id": "min_size", "any": ["500"]},
]


def is_buurten_issue(issue_text: str) -> bool:
    t = issue_text.lower()
    if "brusselsestraat" in t and "telraam" in t:
        return False
    return ("buurt" in t or "naamsestraat" in t or "bevolking" in t) and "q4" in t


def is_buurten_line_issue(issue_text: str) -> bool:
    if is_buurten_issue(issue_text):
        return False
    if "**q2**" in issue_text.lower():
        return False
    t = issue_text.lower()
    return "buurt" in t and ("woonden" in t or "mensen" in t or "inwoners" in t)


def is_buurten_related(issue_text: str) -> bool:
    return is_buurten_issue(issue_text) or is_buurten_line_issue(issue_text)


def line_mentions_for_issue(issue_text: str) -> list[dict]:
    return [BUURTEN_MENTIONS[0]]


_LINE_BUURTEN = (
    ("redingen", "REDINGEN", "Redingen"),
    ("sint-maartensdal", "SINT-MAARTENSDAL", "Sint-Maartensdal"),
)


def buurten_line_residents(issue_text: str) -> list[tuple[str, str]]:
    q = _parse_questions(issue_text).get("Q1", issue_text).lower()
    return [(lookup, label) for key, lookup, label in _LINE_BUURTEN if key in q]


def build_buurten_line_spec(issue_text: str) -> dict[str, Any]:
    qs = _parse_questions(issue_text)
    year = 2024
    if "2023" in issue_text:
        year = 2023
    definition = (
        f"{_STATBEL.replace('<year>', str(year))} Named buurten on 1 January {year}:{_RESIDENTS}"
    )
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": qs.get("Q1", issue_text.strip()),
                "answer_format": "map buurt -> resident count",
                "definition": definition,
            }
        ],
        "assumptions": [],
        "open_questions": [],
        "reason": "",
    }


def buurten_answers_for_issue(issue_text: str, data_dir: Path) -> dict[str, Any]:
    from factory.buurten_reference import residents_on

    year = 2024 if "2024" in issue_text else 2023
    pairs = buurten_line_residents(issue_text)
    if not pairs:
        raise ValueError("issue is not a supported buurten line request")
    return {"Q1": {label: residents_on(data_dir, lookup, year=year) for lookup, label in pairs}}


def write_buurten_line_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    spec = build_buurten_line_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec


def write_buurten_answers_for_issue(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    answers = buurten_answers_for_issue(issue, workspace / "data")
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
    return answers


def _parse_questions(issue_text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for m in re.finditer(r"\*\*(Q\d+)\*\*\s+(.+)", issue_text):
        found[m.group(1)] = m.group(2).strip()
    return found


def build_buurten_spec(issue_text: str) -> dict[str, Any]:
    qs = _parse_questions(issue_text)
  # Q1 definition with ranking rules
    q1_def = (
        f"{_STATBEL} Residents per neighbourhood on 1 January 2022 and 1 January 2024.{_RESIDENTS} "
        "Growth = 100 * (2024 - 2022) / 2022. For neighborhood rankings: exclude sectors whose code "
        "ends in ZZZZ (niet te lokaliseren — not a neighbourhood). Include only sectors with at least "
        "500 residents in the first year (2022) of the comparison (specs/neighborhoods-residents.md). "
        "The three highest percentage growth values, as rank -> growth in %."
    )
    q2_def = (
        f"{_STATBEL} City-wide total on 1 January 2024 for the full municipality of Leuven "
        f"(all sub-municipalities, e.g. Kessel-Lo — specs/resident-requests.md):{_RESIDENTS} "
        "Include ZZZZ-sector people in city totals but not in neighbourhood rankings."
    )
    q3_def = (
        f"{_STATBEL} The residents of neighbourhood LEUVEN NAAMSESTRAAT-NOORD (24062A41-) "
        f"on 1 January 2024.{_RESIDENTS}"
    )
    q4_def = (
        f"{_STATBEL} Residents per km² per neighbourhood on 1 January 2024 (area hm² -> km²).{_RESIDENTS} "
        "The highest density neighbourhood."
    )
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": qs.get(
                    "Q1",
                    "Welke drie buurten van Leuven groeiden procentueel het snelst tussen "
                    "1 januari 2022 en 1 januari 2024?",
                ),
                "answer_format": "map rank 1..3 -> growth in %",
                "definition": q1_def,
            },
            {
                "id": "Q2",
                "question": qs.get(
                    "Q2",
                    "Hoeveel mensen woonden er op 1 januari 2024 in Leuven?",
                ),
                "answer_format": "map inwoners -> count",
                "definition": q2_def,
            },
            {
                "id": "Q3",
                "question": qs.get(
                    "Q3",
                    "Hoeveel mensen woonden er op 1 januari 2024 in de buurt Naamsestraat-Noord?",
                ),
                "answer_format": "map inwoners -> count",
                "definition": q3_def,
            },
            {
                "id": "Q4",
                "question": qs.get(
                    "Q4",
                    "Hoeveel inwoners per km² had de dichtst bevolkte buurt op 1 januari 2024?",
                ),
                "answer_format": "map inwoners_per_km2 -> residents per km²",
                "definition": q4_def,
            },
        ],
        "assumptions": [],
        "open_questions": [],
        "reason": "",
    }


def write_buurten_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    if is_buurten_line_issue(issue):
        return write_buurten_line_spec(workspace)
    spec = build_buurten_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec