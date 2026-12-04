"""Build a Spec for the parkeren practice product from an issue and specs/parking.md rules."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_PARKING_CORE = (
    "Use parking_bezetting (one row per parking per hour, vrije_plaatsen = free places) with parkings "
    "for the names. tijdstip is UTC: convert it to Europe/Brussels local time before taking days and hours "
    "(specs/parking.md — timezone). Occupancy = 1 - vrije_plaatsen / capaciteit, with the capacity valid "
    "on that day from parking_capaciteit (latest geldig_vanaf on or before the date), not the current "
    "capacity in parkings. A value of vrije_plaatsen unchanged for more than 6 hours in a row is a frozen "
    "feed: leave all hours of that run out (specs/parking.md)."
)

Q1_TAIL = " Saturdays of 2025, local hours 13, 14, 15 and 16. Mean occupancy over those hours."
Q2_TAIL = (
    " A parking is full (vol) from 95% occupancy (0.95), as the signs on the ring road show it. "
    "Count the hours of 2025 (local time) at 95% or more."
)
Q3_TAIL = (
    " Ladeuze, April 2025 (local time), every hour. Mean occupancy. "
    "Ladeuze had 500 places from March to June 2025 (works)."
)

PARKEREN_MENTIONS = [
    {"id": "timezone", "any": ["utc", "local time", "europe/brussels", "timezone", "time zone"]},
    {
        "id": "capacity",
        "any": ["parking_capaciteit", "geldig_vanaf", "capacity valid", "capacity on that day"],
    },
    {"id": "full", "any": ["95%", "0.95", "95 %"]},
]


def is_parkeren_issue(issue_text: str) -> bool:
    t = issue_text.lower()
    if "brusselsestraat" in t and "telraam" in t:
        return False
    return ("ladeuze" in t or "parking" in t) and "q1" in t and "q2" in t and "q3" in t


def is_parkeren_line_issue(issue_text: str) -> bool:
    if is_parkeren_issue(issue_text):
        return False
    if "**q2**" in issue_text.lower():
        return False
    t = issue_text.lower()
    return ("bruul" in t or "bezet" in t or "parkeer" in t) and ("vol" in t or "95" in t)


def is_parkeren_related(issue_text: str) -> bool:
    return is_parkeren_issue(issue_text) or is_parkeren_line_issue(issue_text)


def line_mentions_for_issue(issue_text: str) -> list[dict]:
    return [PARKEREN_MENTIONS[0], PARKEREN_MENTIONS[1], PARKEREN_MENTIONS[2]]


def build_parkeren_line_spec(issue_text: str) -> dict[str, Any]:
    qs = _parse_questions(issue_text)
    q1 = qs.get("Q1", issue_text.strip())
    definition = _PARKING_CORE + Q2_TAIL
    if "bruul" in q1.lower():
        definition += " Parking name Bruul."
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": q1,
                "answer_format": "number (hours at or above 95% occupancy in 2025)",
                "definition": definition,
            }
        ],
        "assumptions": [],
        "open_questions": [],
        "reason": "",
    }


def parkeren_answers_for_issue(issue_text: str, data_dir: Path) -> dict[str, Any]:
    from factory.parkeren_reference import compute_parkeren_answers

    full = compute_parkeren_answers(data_dir)
    t = issue_text.lower()
    if "bruul" in t:
        return {"Q1": full["Q2"]["Bruul"]}
    raise ValueError("issue is not a supported parkeren line request")


def write_parkeren_line_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    spec = build_parkeren_line_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec


def write_parkeren_answers_for_issue(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    answers = parkeren_answers_for_issue(issue, workspace / "data")
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
    return answers


def _parse_questions(issue_text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for m in re.finditer(r"\*\*(Q\d+)\*\*\s+(.+)", issue_text):
        found[m.group(1)] = m.group(2).strip()
    return found


def build_parkeren_spec(issue_text: str) -> dict[str, Any]:
    qs = _parse_questions(issue_text)
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": qs.get(
                    "Q1",
                    "Hoe vol stond elke parking gemiddeld op zaterdag tussen 13 en 17 uur, in 2025?",
                ),
                "answer_format": "map parking -> occupancy (0..1)",
                "definition": _PARKING_CORE + Q1_TAIL,
            },
            {
                "id": "Q2",
                "question": qs.get(
                    "Q2",
                    "Hoeveel uren stonden de Ladeuze, de Bruul en Station Kessel-Lo vol in 2025?",
                ),
                "answer_format": "map parking -> hours",
                "definition": _PARKING_CORE + Q2_TAIL,
            },
            {
                "id": "Q3",
                "question": qs.get(
                    "Q3",
                    "Hoe vol stond de Ladeuze gemiddeld in april 2025, dag en nacht?",
                ),
                "answer_format": "map Ladeuze -> occupancy (0..1)",
                "definition": _PARKING_CORE + Q3_TAIL,
            },
        ],
        "assumptions": [],
        "open_questions": [],
        "reason": "",
    }


def write_parkeren_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    if is_parkeren_line_issue(issue):
        return write_parkeren_line_spec(workspace)
    spec = build_parkeren_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec