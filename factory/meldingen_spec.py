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


def write_meldingen_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    spec = build_meldingen_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec