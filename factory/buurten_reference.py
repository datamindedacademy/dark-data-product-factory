"""Reference answers for benchmark/products/buurten from neighborhoods + student-rooms specs."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb

from factory.student_rooms import room_counts_by_sector


def _load_population(con: duckdb.DuckDBPyConnection, data_dir: Path, year: int) -> None:
    path = (data_dir / f"bevolking_{year}.csv").as_posix()
    con.execute(
        f"CREATE OR REPLACE TABLE b{year} AS "
        f"SELECT * FROM read_csv('{path}', delim='|', header=true)"
    )


def _residents_table(con: duckdb.DuckDBPyConnection, data_dir: Path, year: int) -> str:
    table = f"res{year}"
    rooms = room_counts_by_sector(data_dir, __import__("datetime").date(year, 1, 1))
    con.execute(f"CREATE OR REPLACE TABLE _rooms_{year} (CD_SECTOR VARCHAR, rooms BIGINT)")
    if rooms:
        con.executemany(
            f"INSERT INTO _rooms_{year} VALUES (?, ?)",
            list(rooms.items()),
        )
    con.execute(f"""
        CREATE OR REPLACE TABLE {table} AS
        SELECT
          b.CD_SECTOR,
          b.TX_DESCR_SECTOR_NL AS naam,
          b.TOTAL::BIGINT + coalesce(r.rooms, 0) AS residents,
          replace(b."OPPERVLAKKTE IN HM²", ',', '.')::DOUBLE / 100 AS km2
        FROM b{year} b
        LEFT JOIN _rooms_{year} r USING (CD_SECTOR)
    """)
    return table


def compute_buurten_answers(data_dir: Path) -> dict:
    con = duckdb.connect()
    koten = (data_dir / "koten.csv").as_posix()
    con.execute(f"CREATE TABLE koten AS SELECT * FROM read_csv('{koten}')")
    for yr in (2022, 2024):
        _load_population(con, data_dir, yr)
    _residents_table(con, data_dir, 2022)
    _residents_table(con, data_dir, 2024)

    q1_rows = con.execute("""
        WITH g AS (
          SELECT 100.0 * (r24.residents - r22.residents) / r22.residents AS growth
          FROM res2022 r22
          JOIN res2024 r24 USING (CD_SECTOR)
          WHERE NOT r22.CD_SECTOR LIKE '%ZZZZ'
            AND r22.residents >= 500
        )
        SELECT growth FROM g ORDER BY growth DESC LIMIT 3
    """).fetchall()
    q1 = {str(i + 1): row[0] for i, row in enumerate(q1_rows)}

    q2_val = con.execute("SELECT sum(residents)::BIGINT FROM res2024").fetchone()[0]

    q3_val = con.execute("""
        SELECT residents FROM res2024
        WHERE CD_SECTOR = '24062A41-' OR naam ILIKE '%NAAMSESTRAAT-NOORD%'
        LIMIT 1
    """).fetchone()[0]

    q4_val = con.execute("""
        SELECT residents / km2 FROM res2024
        WHERE NOT CD_SECTOR LIKE '%ZZZZ' AND km2 > 0
        ORDER BY residents / km2 DESC
        LIMIT 1
    """).fetchone()[0]

    return {
        "Q1": q1,
        "Q2": {"inwoners": q2_val},
        "Q3": {"inwoners": q3_val},
        "Q4": {"inwoners_per_km2": q4_val},
    }


def residents_on(data_dir: Path, neighbourhood_name: str, year: int = 2024) -> int:
    """Residents (Statbel + eligible kamers) for one buurt name on 1 January year."""
    con = duckdb.connect()
    koten = (data_dir / "koten.csv").as_posix()
    con.execute(f"CREATE TABLE koten AS SELECT * FROM read_csv('{koten}')")
    _load_population(con, data_dir, year)
    table = _residents_table(con, data_dir, year)
    row = con.execute(
        f"SELECT residents FROM {table} WHERE naam ILIKE ? LIMIT 1",
        [f"%{neighbourhood_name}%"],
    ).fetchone()
    if not row:
        raise ValueError(f"neighbourhood not found: {neighbourhood_name}")
    return int(row[0])


def main() -> None:
    import sys

    data = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    print(json.dumps(compute_buurten_answers(data), indent=2))


if __name__ == "__main__":
    main()