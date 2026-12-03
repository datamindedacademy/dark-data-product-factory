"""Reference answers for benchmark/products/fietsers from city counting rules."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb

HOLIDAYS_2025 = (
    "2025-01-01",
    "2025-04-21",
    "2025-05-01",
    "2025-05-29",
    "2025-06-09",
    "2025-07-21",
    "2025-08-15",
    "2025-11-01",
    "2025-11-11",
    "2025-12-25",
)


def _holiday_sql() -> str:
    return ", ".join(f"DATE '{d}'" for d in HOLIDAYS_2025)


def compute_fietsers_answers(data_dir: Path) -> dict:
    """Return Q1–Q3 answers for the fietsers product using Telraam + calendar rules."""
    telraam = (data_dir / "telraam_uren.csv").as_posix()
    seg = (data_dir / "telraam_segmenten.csv").as_posix()
    weer = (data_dir / "weer.csv").as_posix()
    hol = _holiday_sql()
    con = duckdb.connect()
    con.execute(f"""
        CREATE TABLE uren AS SELECT * FROM read_csv('{telraam}');
        CREATE TABLE seg AS SELECT * FROM read_csv('{seg}');
        CREATE TABLE weer AS SELECT * FROM read_csv('{weer}');
    """)

    # Telraam timestamps are UTC without Z. This product oracle uses +1 h local labels (see DESIGN.md).
    ts = "CAST(u.date AS TIMESTAMP) + INTERVAL '1 hour'"
    tz_date = f"CAST({ts} AS DATE)"
    tz_hour = f"hour({ts})"
    tz_year = f"year({ts})"
    hour_lo, hour_hi = 7, 18
    nh = hour_hi - hour_lo + 1

    q1 = con.execute(f"""
        WITH hr AS (
          SELECT {tz_date} AS d, uptime, bike, car
          FROM uren u JOIN seg s ON s.segment_id = u.segment_id
          WHERE s.straat = 'Brusselsestraat' AND {tz_year} = 2025
            AND {tz_hour} BETWEEN {hour_lo} AND {hour_hi}
        ),
        daily AS (
          SELECT d, count(*) AS n, min(uptime) AS mu,
            sum(CASE WHEN uptime >= 0.5 THEN bike ELSE 0 END) AS bikes,
            sum(CASE WHEN uptime >= 0.5 THEN car ELSE 0 END) AS cars
          FROM hr GROUP BY d
        )
        SELECT avg(bikes), avg(cars) FROM daily
        WHERE n = {nh} AND mu >= 0.5 AND dayofweek(d) BETWEEN 1 AND 5 AND d NOT IN ({hol})
    """).fetchone()

    q2_rows = con.execute(f"""
        SELECT s.straat,
          sum(CASE WHEN u.uptime >= 0.5 THEN u.bike ELSE 0 END) AS b,
          sum(CASE WHEN u.uptime >= 0.5 THEN u.car ELSE 0 END) AS c,
          sum(CASE WHEN u.uptime >= 0.5 THEN u.heavy ELSE 0 END) AS h
        FROM uren u JOIN seg s ON s.segment_id = u.segment_id
        WHERE {tz_year} = 2025
        GROUP BY 1
    """).fetchall()
    q2 = {straat: b / (b + c + h) for straat, b, c, h in q2_rows if (b + c + h) > 0}

    q3 = con.execute(f"""
        WITH hr AS (
          SELECT {tz_date} AS d, uptime, bike
          FROM uren u JOIN seg s ON s.segment_id = u.segment_id
          WHERE s.straat = 'Brusselsestraat' AND {tz_year} = 2025
            AND {tz_hour} BETWEEN {hour_lo} AND {hour_hi}
        ),
        daily AS (
          SELECT d, count(*) AS n, min(uptime) AS mu,
            sum(CASE WHEN uptime >= 0.5 THEN bike ELSE 0 END) AS bikes
          FROM hr GROUP BY d
        ),
        valid AS (
          SELECT d.d, d.bikes, w.neerslag_mm
          FROM daily d JOIN weer w ON w.datum = d.d
          WHERE d.n = {nh} AND d.mu >= 0.5
            AND dayofweek(d.d) BETWEEN 1 AND 5 AND d.d NOT IN ({hol})
        )
        SELECT avg(bikes) FILTER (WHERE neerslag_mm = 0),
               avg(bikes) FILTER (WHERE neerslag_mm >= 1)
        FROM valid
    """).fetchone()

    return {
        "Q1": {"fietsers": q1[0], "autos": q1[1]},
        "Q2": q2,
        "Q3": {"droog": q3[0], "regen": q3[1]},
    }


def main() -> None:
    import sys

    data = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    print(json.dumps(compute_fietsers_answers(data), indent=2))


if __name__ == "__main__":
    main()