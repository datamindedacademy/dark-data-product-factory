"""Parking occupancy on Saturdays, full hours, Ladeuze in April (request 202)."""
import json
from pathlib import Path

import duckdb

con = duckdb.connect()
for f in Path("data").glob("*.csv"):
    con.execute(f"create view {f.stem} as select * from read_csv_auto('{f}')")

con.execute("""
create table occ as
with runs as (     -- a value unchanged for more than 6 hours is a frozen feed
  select *, count(*) over (partition by parking_id, run) as run_len
  from (select *, sum(changed) over (partition by parking_id order by tijdstip) as run
        from (select *, (vrije_plaatsen is distinct from lag(vrije_plaatsen)
                         over (partition by parking_id order by tijdstip))::int as changed
              from parking_bezetting))
),
local as (         -- the feed is in UTC
  select parking_id, timezone('Europe/Brussels', timezone('UTC', tijdstip::timestamp)) as lt, vrije_plaatsen
  from runs where run_len <= 6
)
select p.naam, l.lt,
       1 - l.vrije_plaatsen / (select capaciteit from parking_capaciteit c       -- capacity of that day
                               where c.parking_id = l.parking_id and c.geldig_vanaf <= l.lt::date
                               order by c.geldig_vanaf desc limit 1)::double as occ
from local l join parkings p using (parking_id)
""")


def rows(sql):
    return {k: v for k, v in con.execute(sql).fetchall()}


answers = {
    "Q1": rows("""select naam, round(avg(occ), 4) from occ
                  where year(lt) = 2025 and dayofweek(lt) = 6 and hour(lt) between 13 and 17 group by 1"""),
    "Q2": rows("""select naam, count(*) filter (where occ >= 0.95) from occ
                  where year(lt) = 2025 and naam in ('Ladeuze', 'Bruul', 'Station Kessel-Lo') group by 1"""),
    "Q3": rows("""select naam, round(avg(occ), 4) from occ
                  where naam = 'Ladeuze' and lt >= '2025-04-01' and lt < '2025-05-01' group by 1"""),
}
Path("output").mkdir(exist_ok=True)
Path("output/answers.json").write_text(json.dumps(answers, indent=2))
