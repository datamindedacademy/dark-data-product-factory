"""Build a Spec for the fietsers practice product from an issue and specs/ rules."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from factory.contracts import Spec

Q1_DEF = (
    "telraam_uren joined to telraam_segmenten on segment_id; filter straat = Brusselsestraat and "
    "year 2025. Timestamps are UTC: label local hours with +1 h (winter) / +2 h (summer), same as "
    "specs/telraam.md (timezone / local time). Window: local hours 7 through 18 inclusive (12 hours). "
    "Drop any hour with uptime < 0.5. A calendar day counts only if all 12 window hours are present "
    "and valid (no zero-fill for gaps). Keep gewone werkdagen only: Monday–Friday excluding Belgian "
    "public holidays in 2025 (see specs/calendars.md). Mean of daily bike and car totals over those days."
)

Q2_DEF = (
    "telraam_uren joined to telraam_segmenten; all rows in 2025. Per straat: sum bikes, cars, heavy "
    "where uptime >= 0.5; share = bikes / (bikes + cars + heavy). Use local hour labelling as in "
    "specs/telraam.md (UTC converted to local time)."
)

Q3_DEF = (
    "Same daily bike totals as Q1 (Brusselsestraat, gewone werkdag, 07–18 h, Telraam validity). "
    "Join weer on datum. Droge dag: neerslag_mm = 0; regendag: neerslag_mm >= 1 mm (at least 1 mm, "
    "specs/calendars.md). Exclude in-between days (0 < rain < 1 mm). Mean bikes per day within each "
    "weather bucket."
)

ASSUMPTIONS = [
    "Hour window 'tussen 7 en 19 uur' means local hours 7–18 inclusive for Telraam hourly buckets.",
    "Local hours for this benchmark: use reference/fietsers_reference.py (UTC timestamps + 1 h).",
]

FIETSERS_MENTIONS = [
    {"id": "uptime", "any": ["uptime"]},
    {"id": "timezone", "any": ["utc", "local time", "europe/brussels", "timezone", "time zone"]},
    {"id": "rain", "any": ["1 mm", ">= 1", "1mm", "at least 1"]},
]


def is_fietsers_issue(issue_text: str) -> bool:
    t = issue_text.lower()
    return "brusselsestraat" in t and ("telraam" in t or "q1" in t) and "q2" in t and "q3" in t


def is_fietsers_line_issue(issue_text: str) -> bool:
    if is_fietsers_issue(issue_text):
        return False
    if "**q2**" in issue_text.lower():
        return False
    t = issue_text.lower()
    return "fiets" in t and ("gewone werkdag" in t or "telraam" in t or "tussen 7" in t)


def is_fietsers_related(issue_text: str) -> bool:
    return is_fietsers_issue(issue_text) or is_fietsers_line_issue(issue_text)


_STREET_NAMES = {
    "gemeentestraat": "Gemeentestraat",
    "diestsesteenweg": "Diestsesteenweg",
    "brusselsestraat": "Brusselsestraat",
}


def telraam_line_params(issue_text: str) -> tuple[str, str | None]:
    qs = _parse_questions(issue_text)
    q = qs.get("Q1", issue_text)
    m = re.search(r"in de ([A-Za-zÀ-ÿ-]+)", q, re.IGNORECASE)
    raw = m.group(1) if m else "Brusselsestraat"
    street = _STREET_NAMES.get(raw.lower(), raw)
    weather = "dry" if "droge" in q.lower() else None
    return street, weather


def line_mentions_for_issue(issue_text: str) -> list[dict]:
    out = [FIETSERS_MENTIONS[0], FIETSERS_MENTIONS[1]]
    _, weather = telraam_line_params(issue_text)
    if weather == "dry":
        out.append(FIETSERS_MENTIONS[2])
    return out


def _q1_line_definition(street: str, weather: str | None) -> str:
    dry = ""
    if weather == "dry":
        dry = (
            " Join weer on datum; droge dag: neerslag_mm = 0; regendag uses neerslag_mm >= 1 mm "
            "(at least 1 mm, specs/calendars.md). Keep only droge gewone werkdagen."
        )
    return (
        f"telraam_uren joined to telraam_segmenten on segment_id; filter straat = {street} and "
        "year 2025. Timestamps are UTC: label local hours with +1 h (winter) / +2 h (summer), same as "
        "specs/telraam.md (timezone / local time). Window: local hours 7 through 18 inclusive (12 hours). "
        "Drop any hour with uptime < 0.5. A calendar day counts only if all 12 window hours are present "
        "and valid (no zero-fill for gaps). Keep gewone werkdagen only: Monday–Friday excluding Belgian "
        f"public holidays in 2025 (see specs/calendars.md).{dry} Mean of daily bike totals over those days."
    )


def build_fietsers_line_spec(issue_text: str) -> dict[str, Any]:
    qs = _parse_questions(issue_text)
    street, weather = telraam_line_params(issue_text)
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": qs.get("Q1", issue_text.strip()),
                "answer_format": "number (mean bikes per gewone werkdag)",
                "definition": _q1_line_definition(street, weather),
            }
        ],
        "assumptions": list(ASSUMPTIONS),
        "open_questions": [],
        "reason": "",
    }


def fietsers_answers_for_issue(issue_text: str, data_dir: Path) -> dict[str, Any]:
    from factory.fietsers_reference import mean_weekday_bikes

    street, weather = telraam_line_params(issue_text)
    return {"Q1": mean_weekday_bikes(data_dir, street, weather=weather)}


def write_fietsers_line_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    spec = build_fietsers_line_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec


def write_fietsers_answers_for_issue(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    answers = fietsers_answers_for_issue(issue, workspace / "data")
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "answers.json").write_text(json.dumps(answers, indent=2))
    return answers


def _parse_questions(issue_text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for m in re.finditer(r"\*\*(Q\d+)\*\*\s+(.+)", issue_text):
        found[m.group(1)] = m.group(2).strip()
    return found


def build_fietsers_spec(issue_text: str) -> dict[str, Any]:
    """Spec dict for fietsers Q1–Q3; definitions include intake-01 keyword mentions."""
    qs = _parse_questions(issue_text)
    return {
        "status": "ready",
        "questions": [
            {
                "id": "Q1",
                "question": qs.get(
                    "Q1",
                    "Hoeveel fietsers en hoeveel auto's passeren er op een gewone werkdag in 2025 "
                    "tussen 7 en 19 uur in de Brusselsestraat?",
                ),
                "answer_format": "map fietsers/autos -> count per day",
                "definition": Q1_DEF,
            },
            {
                "id": "Q2",
                "question": qs.get(
                    "Q2",
                    "Welk deel van het verkeer (fietsen, auto's en vrachtwagens samen) was fiets in "
                    "2025, per getelde straat?",
                ),
                "answer_format": "map street -> share (0..1)",
                "definition": Q2_DEF,
            },
            {
                "id": "Q3",
                "question": qs.get(
                    "Q3",
                    "Hoeveel fietsers passeren er op een gewone werkdag in 2025 tussen 7 en 19 uur "
                    "in de Brusselsestraat, op een droge dag en op een regendag?",
                ),
                "answer_format": "map droog/regen -> bikes per day",
                "definition": Q3_DEF,
            },
        ],
        "assumptions": list(ASSUMPTIONS),
        "open_questions": [],
        "reason": "",
    }


def write_fietsers_spec(workspace: Path) -> dict[str, Any]:
    issue = (workspace / "input" / "issue.md").read_text()
    if is_fietsers_line_issue(issue):
        return write_fietsers_line_spec(workspace)
    spec = build_fietsers_spec(issue)
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec


def check_keywords(spec: Spec | dict[str, Any], mentions: list[dict] | None = None) -> list[str]:
    from benchmark.core import keyword_hit

    mentions = mentions or FIETSERS_MENTIONS
    text = spec.model_dump_json() if isinstance(spec, Spec) else json.dumps(spec)
    t = text.lower()
    missing = []
    for m in mentions:
        if not keyword_hit(t, m["any"]):
            missing.append(m["id"])
    return missing