"""SQL building blocks from specs (calendars, telraam timezone). No answer oracles."""

from __future__ import annotations

from leuven.calendars import holidays_sql
from leuven.timezone_local import local_ts_expr

CREW_WORKING_DAY_HINT = """\
Meldingen resolution time uses crew working days (specs/calendars.md, specs/citizen-reports.md):
- Count Monday–Friday only, excluding Belgian public holidays in the report year.
- 11 July is excluded (Flemish holiday — city crews off).
- Report day is excluded; solve day is included.
Implement by generating dates between gemeld_op + 1 day and opgelost_op and filtering each day.\
"""


def telraam_local_time(utc_column: str) -> str:
    """SQL expression: UTC Telraam/parking timestamp → Europe/Brussels local time."""
    return local_ts_expr(utc_column)


def public_holidays_2025_sql() -> str:
    """Comma-separated DATE literals for 2025 Belgian public holidays (specs/calendars.md)."""
    return holidays_sql()


def gewone_werkdag_sql(date_expr: str) -> str:
    """SQL predicate: true on Mon–Fri gewone werkdag, excluding 2025 public holidays."""
    hol = public_holidays_2025_sql()
    return (
        f"dayofweek({date_expr}) between 1 and 5 "
        f"and cast({date_expr} as date) not in ({hol})"
    )