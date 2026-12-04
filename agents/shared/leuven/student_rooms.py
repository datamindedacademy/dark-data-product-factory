"""Student room counting rules from specs/student-rooms.md."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import duckdb


def eligible_room_count_sql(reference_date: dt.date, koten_table: str = "koten") -> str:
    """SQL expression: count of eligible kamers on reference_date (1 January of year Y)."""
    y = reference_date.year
    return f"""
    (SELECT count(*)::BIGINT FROM {koten_table} k
     WHERE k.type = 'kamer'
       AND try_cast(k.geregistreerd_sinds AS INTEGER) < {y}
       AND (k.stopgezet_in IS NULL OR trim(cast(k.stopgezet_in AS VARCHAR)) = ''
            OR try_cast(k.stopgezet_in AS INTEGER) >= {y}))
    """


def room_counts_by_sector(data_dir: Path, reference_date: dt.date) -> dict[str, int]:
    """Eligible kamers per CD_SECTOR on reference_date."""
    koten = (data_dir / "koten.csv").as_posix()
    y = reference_date.year
    con = duckdb.connect()
    con.execute(f"CREATE TABLE koten AS SELECT * FROM read_csv('{koten}')")
    rows = con.execute(f"""
        SELECT CD_SECTOR, count(*)::BIGINT
        FROM koten
        WHERE type = 'kamer'
          AND try_cast(geregistreerd_sinds AS INTEGER) < {y}
          AND (stopgezet_in IS NULL OR trim(cast(stopgezet_in AS VARCHAR)) = ''
               OR try_cast(stopgezet_in AS INTEGER) >= {y})
        GROUP BY 1
    """).fetchall()
    return {sec: n for sec, n in rows}


def is_room_eligible(
    geregistreerd_sinds: int | None,
    stopgezet_in: int | None,
    reference_year: int,
) -> bool:
    """Python check for spec examples on 1 January reference_year."""
    if geregistreerd_sinds is None or geregistreerd_sinds >= reference_year:
        return False
    if stopgezet_in is None:
        return True
    return stopgezet_in >= reference_year