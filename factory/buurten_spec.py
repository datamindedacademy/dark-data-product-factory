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
    spec = build_buurten_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec