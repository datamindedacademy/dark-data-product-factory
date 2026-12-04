"""Leuven's calendar rules in code, so the model never reasons about dates (specs/calendars.md).

Plain functions, plus calendar_tools(workspace): the three tools the agents get.
"""

from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

FLEMISH_HOLIDAY = (7, 11)  # 11 July: not a public holiday, but the city's crews are off


def easter(year: int) -> date:
    """Easter Sunday (Gregorian calendar, the 'anonymous' algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def public_holidays(year: int) -> dict[date, str]:
    """Belgium's ten public holidays of a year."""
    e = easter(year)
    return {
        date(year, 1, 1): "New Year's Day",
        e + timedelta(days=1): "Easter Monday",
        date(year, 5, 1): "Labour Day",
        e + timedelta(days=39): "Ascension",
        e + timedelta(days=50): "Whit Monday",
        date(year, 7, 21): "National Day",
        date(year, 8, 15): "Assumption",
        date(year, 11, 1): "All Saints' Day",
        date(year, 11, 11): "Armistice Day",
        date(year, 12, 25): "Christmas Day",
    }


def is_working_day(d: date) -> bool:
    """Monday to Friday, not a public holiday."""
    return d.weekday() < 5 and d not in public_holidays(d.year)


def is_crew_working_day(d: date) -> bool:
    """A working day that is not 11 July: the city's crews are off on the Flemish holiday."""
    return is_working_day(d) and (d.month, d.day) != FLEMISH_HOLIDAY


def crew_working_days_between(reported: date, solved: date) -> int:
    """Resolution time: crew working days after the report day, up to and including the solve day."""
    n, d = 0, reported + timedelta(days=1)
    while d <= solved:
        n += is_crew_working_day(d)
        d += timedelta(days=1)
    return n


def _day(text: str) -> date:
    return date.fromisoformat(str(text).strip()[:10])


def calendar_tools(workspace: Path) -> list:
    """The calendar tools for one workspace."""

    def check_date(day: str) -> str:
        """Is a date (YYYY-MM-DD) a working day and a crew working day in Leuven? Says why not."""
        d = _day(day)
        why = []
        if d.weekday() >= 5:
            why.append("weekend")
        if d in public_holidays(d.year):
            why.append(f"public holiday ({public_holidays(d.year)[d]})")
        if (d.month, d.day) == FLEMISH_HOLIDAY:
            why.append("11 July, Flemish holiday: crews are off")
        return (f"{d.isoformat()} ({d:%A}): working day {'yes' if is_working_day(d) else 'no'}, "
                f"crew working day {'yes' if is_crew_working_day(d) else 'no'}"
                + (f". Reason: {'; '.join(why)}" if why else ""))

    def resolution_days(reported: str, solved: str) -> str:
        """How many crew working days a report took to solve (YYYY-MM-DD dates). The report day
        doesn't count, the solve day does; weekends, public holidays and 11 July are skipped."""
        r, s = _day(reported), _day(solved)
        if s < r:
            return "error: solved is before reported"
        counted = [d for d in (r + timedelta(days=i) for i in range(1, (s - r).days + 1)) if is_crew_working_day(d)]
        return f"{len(counted)} crew working days (counted: {', '.join(f'{d:%a} {d}' for d in counted) or 'none'})"

    def write_calendar(first_year: int = 2024, last_year: int = 2025) -> str:
        """Write output/calendar.csv: one row per day with weekday, public_holiday, working_day and
        crew_working_day. Join it in your analysis instead of working out dates yourself."""
        path = workspace / "output" / "calendar.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "weekday", "public_holiday", "working_day", "crew_working_day"])
            d = date(first_year, 1, 1)
            while d.year <= last_year:
                w.writerow([d.isoformat(), f"{d:%A}", public_holidays(d.year).get(d, ""),
                            is_working_day(d), is_crew_working_day(d)])
                d += timedelta(days=1)
        return (f"Wrote {path.relative_to(workspace)} ({first_year}-{last_year}). In DuckDB: "
                "read_csv_auto('output/calendar.csv'). Normal working day: where working_day. "
                "Resolution time: count(*) of crew_working_day rows with date > reported and date <= solved.")

    return [check_date, resolution_days, write_calendar]
