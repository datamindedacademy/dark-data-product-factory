"""Shared calendar rules from specs/calendars.md."""

from __future__ import annotations

import datetime as dt
from typing import Iterable

PUBLIC_HOLIDAYS_2025: tuple[dt.date, ...] = (
    dt.date(2025, 1, 1),
    dt.date(2025, 4, 21),
    dt.date(2025, 5, 1),
    dt.date(2025, 5, 29),
    dt.date(2025, 6, 9),
    dt.date(2025, 7, 21),
    dt.date(2025, 8, 15),
    dt.date(2025, 11, 1),
    dt.date(2025, 11, 11),
    dt.date(2025, 12, 25),
)


def holidays_sql(dates: Iterable[dt.date] | None = None) -> str:
    ds = dates or PUBLIC_HOLIDAYS_2025
    return ", ".join(f"DATE '{d.isoformat()}'" for d in ds)


def is_working_day(d: dt.date, holidays: Iterable[dt.date] | None = None) -> bool:
    """Monday–Friday, excluding Belgian public holidays."""
    if d.weekday() >= 5:
        return False
    hol = set(holidays or PUBLIC_HOLIDAYS_2025)
    return d not in hol


def is_crew_working_day(d: dt.date, holidays: Iterable[dt.date] | None = None) -> bool:
    """Working day and not 11 July (Flemish holiday — city crews off)."""
    if d.month == 7 and d.day == 11:
        return False
    return is_working_day(d, holidays)


def resolution_working_days(
    reported: dt.date,
    solved: dt.date,
    holidays: Iterable[dt.date] | None = None,
) -> int:
    """Crew working days from report to solve; report day excluded, solve day included."""
    if solved < reported:
        return 0
    n = 0
    d = reported + dt.timedelta(days=1)
    while d <= solved:
        if is_crew_working_day(d, holidays):
            n += 1
        d += dt.timedelta(days=1)
    return n


def weather_bucket(neerslag_mm: float) -> str:
    if neerslag_mm == 0:
        return "dry"
    if neerslag_mm >= 1:
        return "rainy"
    return "in_between"