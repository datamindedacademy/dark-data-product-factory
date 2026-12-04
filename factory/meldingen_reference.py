"""Reference answers for citizen reports (specs/citizen-reports.md + calendars.md)."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import duckdb

from factory.calendars import resolution_working_days


def _is_resident(kanaal: str) -> bool:
    return kanaal != "wijkploeg"


def resolution_days(reported: dt.date, solved: dt.date) -> int:
    return resolution_working_days(reported, solved)


def compute_meldingen_answers(data_dir: Path) -> dict:
    mel = (data_dir / "meldingen.csv").as_posix()
    con = duckdb.connect()
    con.execute(f"CREATE TABLE meldingen AS SELECT * FROM read_csv('{mel}')")
    rows = con.execute("""
        SELECT melding_id, cast(gemeld_op as date) AS gemeld,
          cast(opgelost_op as date) AS opgelost,
          categorie, CD_SECTOR, kanaal
        FROM meldingen
        WHERE status = 'opgelost' AND opgelost_op IS NOT NULL
    """).fetchall()

    resident_rows = [r for r in rows if _is_resident(r[5])]

    q1 = sum(
        1
        for _id, g, o, cat, _sec, kan in resident_rows
        if g.year == 2025 and cat == "zwerfvuil"
    )

    # Q2: deduplicated resident verlichting problems in 2024 (first report per sector+category window).
    verlichting_2024 = [
        r for r in resident_rows if r[3] == "verlichting" and r[1].year == 2024
    ]
    verlichting_2024.sort(key=lambda r: (r[1], r[0]))
    kept: list[tuple[dt.date, str, str]] = []

    def counts_as_new(gemeld: dt.date, cat: str, sec: str) -> bool:
        for g0, c0, s0 in kept:
            if c0 == cat and s0 == sec and g0 <= gemeld and (gemeld - g0).days <= 3:
                return False
        return True

    for r in verlichting_2024:
        gemeld, cat, sec = r[1], r[3], r[4]
        if counts_as_new(gemeld, cat, sec):
            kept.append((gemeld, cat, sec))
    q2 = len(kept)

    solve_days = [
        resolution_days(r[1], r[2])
        for r in resident_rows
        if r[3] == "verlichting" and r[1].year == 2024 and r[2] >= r[1]
    ]
    q3 = sum(solve_days) / len(solve_days) if solve_days else 0.0

    return {"Q1": {"meldingen": q1}, "Q2": {"problemen": q2}, "Q3": {"dagen": q3}}


def main() -> None:
    import sys

    data = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    print(json.dumps(compute_meldingen_answers(data), indent=2))


if __name__ == "__main__":
    main()