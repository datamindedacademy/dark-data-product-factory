"""Reference answers for benchmark/products/parkeren from specs/parking.md rules."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb

from factory.timezone_local import local_ts_expr


def compute_parkeren_answers(data_dir: Path) -> dict:
    """Return Q1–Q3 answers for the parkeren product."""
    bez = (data_dir / "parking_bezetting.csv").as_posix()
    park = (data_dir / "parkings.csv").as_posix()
    cap = (data_dir / "parking_capaciteit.csv").as_posix()
    con = duckdb.connect()
    con.execute(f"""
        CREATE TABLE bezetting AS SELECT * FROM read_csv('{bez}');
        CREATE TABLE parkings AS SELECT * FROM read_csv('{park}');
        CREATE TABLE cap AS SELECT * FROM read_csv('{cap}');
    """)
    local = local_ts_expr("b.tijdstip")
    con.execute(f"""
        CREATE TABLE hourly AS
        SELECT b.parking_id, p.naam,
          {local} AS local_ts,
          CAST({local} AS DATE) AS local_d,
          hour({local}) AS local_h,
          year({local}) AS y,
          b.vrije_plaatsen
        FROM bezetting b JOIN parkings p ON p.parking_id = b.parking_id;
    """)
    con.execute("""
        CREATE TABLE with_cap AS
        SELECT h.*, c.capaciteit,
          1.0 - h.vrije_plaatsen::DOUBLE / c.capaciteit AS occ
        FROM hourly h
        ASOF JOIN (
          SELECT parking_id, CAST(geldig_vanaf AS DATE) AS vanaf, capaciteit FROM cap
        ) c ON h.parking_id = c.parking_id AND h.local_d >= c.vanaf;
    """)
    con.execute("""
        CREATE TABLE base AS
        WITH flagged AS (
          SELECT *,
            (vrije_plaatsen = lag(vrije_plaatsen) OVER (PARTITION BY parking_id ORDER BY local_ts))
              AS same_as_prev
          FROM with_cap
        ),
        streak AS (
          SELECT *,
            sum(CASE WHEN same_as_prev THEN 0 ELSE 1 END)
              OVER (PARTITION BY parking_id ORDER BY local_ts) AS streak_id
          FROM flagged
        ),
        streak_len AS (
          SELECT *, count(*) OVER (PARTITION BY parking_id, streak_id) AS streak_n
          FROM streak
        )
        SELECT * FROM streak_len WHERE streak_n <= 6;
    """)

    q1_rows = con.execute("""
        SELECT naam, avg(occ)
        FROM base
        WHERE y = 2025 AND dayofweek(local_d) = 6 AND local_h IN (13, 14, 15, 16)
        GROUP BY 1
    """).fetchall()
    q1 = {naam: occ for naam, occ in q1_rows}

    q2_rows = con.execute("""
        SELECT naam, count(*)::BIGINT
        FROM base
        WHERE y = 2025 AND naam IN ('Ladeuze', 'Bruul', 'Station Kessel-Lo') AND occ >= 0.95
        GROUP BY 1
    """).fetchall()
    q2 = {naam: n for naam, n in q2_rows}

    q3_val = con.execute("""
        SELECT avg(occ)
        FROM base
        WHERE y = 2025 AND naam = 'Ladeuze' AND month(local_d) = 4
    """).fetchone()[0]

    return {"Q1": q1, "Q2": q2, "Q3": {"Ladeuze": q3_val}}


def main() -> None:
    import sys

    data = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    print(json.dumps(compute_parkeren_answers(data), indent=2))


if __name__ == "__main__":
    main()