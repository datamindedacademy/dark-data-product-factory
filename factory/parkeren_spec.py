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
    spec = build_parkeren_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec