"""Parking occupancy on Saturdays, full hours, Ladeuze in April (request 202)."""
import json
from pathlib import Path

import duckdb

con = duckdb.connect()
for f in Path("data").glob("*.csv"):
    con.execute(f"create view {f.stem} as select * from read_csv_auto('{f}')")

con.execute("""
create table occ as
with feed as (     -- the feed is in UTC; islands of equal readings by the row-number difference
  select parking_id, vrije_plaatsen,
         (tijdstip at time zone 'UTC') at time zone 'Europe/Brussels' as lt,
         row_number() over (partition by parking_id order by tijdstip)
       - row_number() over (partition by parking_id, vrije_plaatsen order by tijdstip) as island
  from parking_bezetting
),
alive as (         -- an island of more than 6 hours is a frozen feed: drop all of it
  select * from feed
  qualify count(*) over (partition by parking_id, vrije_plaatsen, island) <= 6
)
select p.naam, a.lt, 1 - a.vrije_plaatsen / c.capaciteit::double as occ
from alive a
asof join parking_capaciteit c          -- capacity of that day: latest geldig_vanaf <= the date
  on c.parking_id = a.parking_id and a.lt::date >= c.geldig_vanaf
join parkings p on p.parking_id = a.parking_id
""")


def rows(sql):
    return {k: v for k, v in con.execute(sql).fetchall()}


answers = {
    "Q1": rows("""select naam, round(avg(occ), 4) from occ
                  where year(lt) = 2025 and dayofweek(lt) = 6 and hour(lt) >= 13 and hour(lt) < 17 group by 1"""),
    "Q2": rows("""select naam, sum(case when occ >= 0.95 then 1 else 0 end) from occ
                  where lt >= '2025-01-01' and lt < '2026-01-01' and naam in ('Ladeuze', 'Bruul', 'Station Kessel-Lo')
                  group by 1"""),
    "Q3": rows("""select naam, round(avg(occ), 4) from occ
                  where naam = 'Ladeuze' and year(lt) = 2025 and month(lt) = 4 group by 1"""),
}
Path("output").mkdir(exist_ok=True)
Path("output/answers.json").write_text(json.dumps(answers, indent=2))
