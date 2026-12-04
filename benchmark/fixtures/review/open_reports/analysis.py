"""Resident reports of 2025, and how many are still waiting (request 207)."""
import json
from pathlib import Path

import duckdb

con = duckdb.connect()
for f in Path("data").glob("*.csv"):
    con.execute(f"create view {f.stem} as select * from read_csv_auto('{f}')")

con.execute("""
create table reports as
with resident as (    -- wijkploeg is the city's own crew, not a resident
  select * from meldingen where kanaal <> 'wijkploeg'
),
flagged as (          -- over 2024 and 2025, so a report early in January can follow one in December
  select *, gemeld_op - lag(gemeld_op) over (partition by categorie, CD_SECTOR
                                             order by gemeld_op, melding_id) <= 3 as duplicate
  from resident
)
select * from flagged
where duplicate is not true
""")


def rows(sql):
    return {k: v for k, v in con.execute(sql).fetchall()}


answers = {
    "Q1": rows("""select 'meldingen', count(*) from reports where year(gemeld_op) = 2025"""),
    "Q2": rows("""select categorie, count(*) from reports
                  where year(gemeld_op) = 2025 and status = 'nieuw' group by 1 order by 1"""),
}
Path("output").mkdir(exist_ok=True)
Path("output/answers.json").write_text(json.dumps(answers, indent=2))
