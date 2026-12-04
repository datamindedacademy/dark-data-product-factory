"""Resident reports about litter, and resolution time in working days (request 206)."""
import json
from pathlib import Path

import duckdb

con = duckdb.connect()
for f in Path("data").glob("*.csv"):
    con.execute(f"create view {f.stem} as select * from read_csv_auto('{f}')")

HOLIDAYS = [  # Belgian public holidays; opgelost_op runs to 2025-12-31
    "2024-01-01", "2024-04-01", "2024-05-01", "2024-05-09", "2024-05-20",
    "2024-07-21", "2024-08-15", "2024-11-01", "2024-11-11", "2024-12-25",
    "2025-01-01", "2025-04-21", "2025-05-01", "2025-05-29", "2025-06-09",
    "2025-07-21", "2025-08-15", "2025-11-01", "2025-11-11", "2025-12-25",
]
CREW_OFF = ["2024-07-11", "2025-07-11"]  # the crews are off on 11 July
con.execute(f"""
create table workday as
select d::date as d from range(date '2024-01-01', date '2026-01-01', interval 1 day) t(d)
where isodow(d) <= 5 and d::date not in ({", ".join(f"date '{h}'" for h in HOLIDAYS + CREW_OFF)})
""")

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
select r.*, (select count(*) from workday w where w.d > r.gemeld_op and w.d <= r.opgelost_op) as werkdagen
from flagged r
where duplicate is not true
""")

assert con.execute("""select count(*) from workday
                      where d > date '2025-07-09' and d <= date '2025-07-15'""").fetchone()[0] == 3


def rows(sql):
    return {k: v for k, v in con.execute(sql).fetchall()}


SOLVED = "status = 'opgelost' and opgelost_op is not null"
answers = {
    "Q1": rows("""select 'meldingen', count(*) from reports
                  where categorie = 'zwerfvuil' and year(gemeld_op) = 2025"""),
    "Q2": rows(f"""select categorie, avg(werkdagen) from reports
                   where {SOLVED} and year(gemeld_op) = 2025 group by 1 order by 1"""),
    "Q3": rows(f"""select 'werkdagen', avg(werkdagen) from reports
                   where {SOLVED} and gemeld_op >= '2025-07-01' and gemeld_op < '2025-08-01'"""),
}
Path("output").mkdir(exist_ok=True)
Path("output/answers.json").write_text(json.dumps(answers, indent=2))
