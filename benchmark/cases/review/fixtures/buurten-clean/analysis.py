"""Residents of Leuven, growth and density (request 203)."""
import json
from pathlib import Path

import duckdb

con = duckdb.connect()
for f in Path("data").glob("*.csv"):
    con.execute(f"create view {f.stem} as select * from read_csv_auto('{f}')")


def residents(year):
    """Statbel plus the student rooms that count on 1 January of that year."""
    return f"""
    select b.CD_SECTOR, b.TX_DESCR_SECTOR_NL as naam, b.TOTAL + coalesce(r.n, 0) as res,
           replace(b."OPPERVLAKKTE IN HM²", ',', '.')::double / 100 as km2
    from bevolking_{year} b
    left join (select CD_SECTOR, count(*) as n from koten
               where type = 'kamer'
                 and geregistreerd_sinds < {year}
                 and (stopgezet_in is null or stopgezet_in >= {year})
               group by 1) r using (CD_SECTOR)"""


growth = con.execute(f"""
    select 100.0 * (b.res - a.res) / a.res from ({residents(2022)}) a join ({residents(2024)}) b using (CD_SECTOR)
    where a.res >= 500 and a.CD_SECTOR not like '%ZZZZ' order by 1 desc limit 3""").fetchall()
city = con.execute(f"select sum(res) from ({residents(2024)})").fetchone()[0]
naamsestraat = con.execute(f"select res from ({residents(2024)}) where CD_SECTOR = '24062A41-'").fetchone()[0]
density = con.execute(f"""select max(res / km2) from ({residents(2024)})
                          where km2 > 0 and CD_SECTOR not like '%ZZZZ'""").fetchone()[0]

answers = {
    "Q1": {str(i + 1): g[0] for i, g in enumerate(growth)},
    "Q2": {"inwoners": city},
    "Q3": {"inwoners": naamsestraat},
    "Q4": {"inwoners_per_km2": density},
}
Path("output").mkdir(exist_ok=True)
Path("output/answers.json").write_text(json.dumps(answers, indent=2))
