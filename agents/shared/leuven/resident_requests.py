"""Enforce specs/resident-requests.md in generated specs."""

from __future__ import annotations

import json
import re
from typing import Any


def spec_mentions_full_municipality(text: str) -> bool:
    """True when scope explicitly covers the full municipality (incl. sub-municipalities)."""
    t = text.lower()
    cues = (
        "full municipality",
        "hele gemeente",
        "volledige gemeente",
        "kessel-lo",
        "sub-municip",
        "deelgemeente",
        "city-wide",
        "hele stad",
    )
    return any(c in t for c in cues)


def spec_has_single_answer_per_question(spec: dict[str, Any] | str) -> bool:
    """Each question should have one clear answer shape (no multi-number footnote patterns)."""
    if isinstance(spec, str):
        spec = json.loads(spec)
    for q in spec.get("questions") or []:
        definition = (q.get("definition") or "").lower()
        if re.search(r"footnote|three numbers|drie cijfers|multiple definitions", definition):
            return False
    return True