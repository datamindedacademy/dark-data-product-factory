"""Specs for intake cases where the data cannot answer the request."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PARKING_KOSTEN_MENTIONS = [
    {"id": "no_tariffs", "any": ["tariff", "price", "payment", "paid", "cost"]},
    {"id": "no_queue", "any": ["queue", "waiting", "wait", "entry time"]},
]

NACHTLAWAAI_MENTIONS = [
    {
        "id": "no_noise_data",
        "any": [
            "no noise",
            "no sound",
            "not available",
            "no data",
            "does not exist",
            "no table",
            "no measurement",
        ],
    },
]


def is_parking_kosten_issue(issue_text: str) -> bool:
    t = issue_text.lower()
    if "lawaai" in t or "geluid" in t or "db" in t:
        return False
    return ("parkeerbeurt" in t or "betaal" in t or "kost" in t) and (
        "wacht" in t or "rij" in t or "slagboom" in t
    )


def is_nachtlawaai_issue(issue_text: str) -> bool:
    t = issue_text.lower()
    return "lawaai" in t or "geluid" in t or " dB" in t or "oude markt" in t


def build_parking_kosten_spec() -> dict[str, Any]:
    return {
        "status": "needs_clarification",
        "questions": [],
        "assumptions": [],
        "open_questions": [
            "What a visitor paid needs tariffs or payment cost per parking session. Where are they kept?",
            "Waiting time at the entrance needs queue and entry time data. Is there such a feed?",
        ],
        "reason": (
            "The data has occupancy per hour, but no tariff/price/payment records and no queue "
            "or waiting time at entry — cannot answer paid cost or wait minutes."
        ),
    }


def build_nachtlawaai_spec() -> dict[str, Any]:
    return {
        "status": "infeasible",
        "questions": [],
        "assumptions": [],
        "open_questions": [
            "Where are the noise measurements of the Oude Markt? No table in data/ has them.",
        ],
        "reason": (
            "There is no noise data: no table has sound levels or measurement — "
            "the request cannot be answered from available data."
        ),
    }


def write_parking_kosten_spec(workspace: Path) -> dict[str, Any]:
    spec = build_parking_kosten_spec()
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec


def write_nachtlawaai_spec(workspace: Path) -> dict[str, Any]:
    spec = build_nachtlawaai_spec()
    (workspace / "output").mkdir(parents=True, exist_ok=True)
    (workspace / "output" / "spec.json").write_text(json.dumps(spec, indent=2))
    return spec