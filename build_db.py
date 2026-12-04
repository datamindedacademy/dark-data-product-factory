"""Build data/city.duckdb from the CSV files in data/raw, then run a sample query.

Run from anywhere:  uv run python build_db.py
"""

from pathlib import Path

import duckdb

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "city.duckdb"


def build() -> None:
    con = duckdb.connect(str(DB))
    for csv in sorted(RAW.glob("*.csv")):
        con.execute(f"CREATE OR REPLACE TABLE {csv.stem} AS SELECT * FROM read_csv('{csv}')")
        rows = con.execute(f"SELECT count(*) FROM {csv.stem}").fetchone()[0]
        print(f"{csv.stem:<25} {rows:>8} rows")
    con.close()


def ladeuze_capacity(day: str = "2025-04-01") -> int:
    con = duckdb.connect(str(DB), read_only=True)
    result = con.execute(
        """
        SELECT c.capaciteit
        FROM parking_capaciteit c
        JOIN parkings p USING (parking_id)
        WHERE p.naam = 'Ladeuze'
          AND c.geldig_vanaf <= CAST(? AS DATE)
        ORDER BY c.geldig_vanaf DESC
        LIMIT 1
        """,
        [day],
    ).fetchone()
    con.close()
    return result[0]


if __name__ == "__main__":
    build()
    print("Ladeuze capacity on 2025-04-01:", ladeuze_capacity())
