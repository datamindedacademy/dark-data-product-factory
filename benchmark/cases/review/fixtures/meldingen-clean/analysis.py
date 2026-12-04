"""Reports of residents: problems in 2025 and working days to solve in July 2025 (request 310)."""
import json
from datetime import date, timedelta
from pathlib import Path

import duckdb

con = duckdb.connect()
for f in Path("data").glob("*.csv"):
    con.execute(f"create view {f.stem} as select * from read_csv_auto('{f}')")

HOLIDAYS = {date(2025, 1, 1), date(2025, 4, 21), date(2025, 5, 1), date(2025, 5, 29), date(2025, 6, 9),
            date(2025, 7, 21), date(2025, 8, 15), date(2025, 11, 1), date(2025, 11, 11), date(2025, 12, 25)}
CREW_OFF = {date(2025, 7, 11)}  # the crews are off, so it is not a working day for solving

rows = con.execute("""
    select categorie, CD_SECTOR, gemeld_op, opgelost_op from meldingen
    where kanaal <> 'wijkploeg'
    order by categorie, CD_SECTOR, gemeld_op, melding_id""").fetchall()

problems, previous = [], {}
for categorie, sector, gemeld, opgelost in rows:
    key = (categorie, sector)
    repeat = key in previous and (gemeld - previous[key]).days <= 3
    previous[key] = gemeld
    if not repeat:
        problems.append((categorie, gemeld, opgelost))


def working_days(start, end):
    days = (start + timedelta(n) for n in range(1, (end - start).days + 1))
    return sum(1 for d in days if d.weekday() < 5 and d not in HOLIDAYS and d not in CREW_OFF)


q1 = {c: sum(1 for cat, g, _ in problems if cat == c and g.year == 2025) for c in ("wegdek", "graffiti")}
q2 = {}
for c in ("fietspad", "graffiti"):
    days = [working_days(g, o) for cat, g, o in problems
            if cat == c and (g.year, g.month) == (2025, 7) and o is not None]
    q2[c] = sum(days) / len(days)

Path("output").mkdir(exist_ok=True)
Path("output/answers.json").write_text(json.dumps({"Q1": q1, "Q2": q2}, indent=2))
