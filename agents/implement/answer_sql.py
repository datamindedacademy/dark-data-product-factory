"""Run product SQL against data/ using sql_fragments (tests and sql/ template validation only)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import importlib.util

import duckdb

_HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("sql_fragments", _HERE / "sql_fragments.py")
sf = importlib.util.module_from_spec(_spec)
assert _spec.loader
_spec.loader.exec_module(sf)


def _load_telraam(con: duckdb.DuckDBPyConnection, data_dir: Path) -> None:
    con.execute(
        f"""
        create or replace table uren as select * from read_csv('{data_dir / "telraam_uren.csv"}');
        create or replace table seg as select * from read_csv('{data_dir / "telraam_segmenten.csv"}');
        create or replace table weer as select * from read_csv('{data_dir / "weer.csv"}');
        """
    )


def compute_fietsers_answers(data_dir: Path) -> dict[str, Any]:
    ts = sf.telraam_local_time("u.date")
    tz_date = f"cast({ts} as date)"
    tz_hour = f"hour({ts})"
    tz_year = f"year({ts})"
    hour_lo, hour_hi, nh = 7, 18, 12
    con = duckdb.connect()
    _load_telraam(con, data_dir)
    q1 = con.execute(
        f"""
        with hr as (
          select {tz_date} as d, uptime, bike, car
          from uren u join seg s on s.segment_id = u.segment_id
          where s.straat = 'Brusselsestraat' and {tz_year} = 2025
            and {tz_hour} between {hour_lo} and {hour_hi}
        ),
        daily as (
          select d, count(*) as n, min(uptime) as mu,
            sum(case when uptime >= 0.5 then bike else 0 end) as bikes,
            sum(case when uptime >= 0.5 then car else 0 end) as cars
          from hr group by d
        )
        select avg(bikes), avg(cars) from daily
        where n = {nh} and mu >= 0.5 and {sf.gewone_werkdag_sql('d')}
        """
    ).fetchone()
    q2_rows = con.execute(
        f"""
        select s.straat,
          sum(case when u.uptime >= 0.5 then u.bike else 0 end) as b,
          sum(case when u.uptime >= 0.5 then u.car else 0 end) as c,
          sum(case when u.uptime >= 0.5 then u.heavy else 0 end) as h
        from uren u join seg s on s.segment_id = u.segment_id
        where {tz_year} = 2025
        group by 1
        """
    ).fetchall()
    q2 = {straat: b / (b + c + h) for straat, b, c, h in q2_rows if (b + c + h) > 0}
    q3 = con.execute(
        f"""
        with hr as (
          select {tz_date} as d, uptime, bike
          from uren u join seg s on s.segment_id = u.segment_id
          where s.straat = 'Brusselsestraat' and {tz_year} = 2025
            and {tz_hour} between {hour_lo} and {hour_hi}
        ),
        daily as (
          select d, count(*) as n, min(uptime) as mu,
            sum(case when uptime >= 0.5 then bike else 0 end) as bikes
          from hr group by d
        ),
        valid as (
          select d.d, d.bikes, w.neerslag_mm
          from daily d join weer w on w.datum = d.d
          where d.n = {nh} and d.mu >= 0.5 and {sf.gewone_werkdag_sql('d.d')}
        )
        select avg(bikes) filter (where neerslag_mm = 0),
               avg(bikes) filter (where neerslag_mm >= 1)
        from valid
        """
    ).fetchone()
    return {
        "Q1": {"fietsers": q1[0], "autos": q1[1]},
        "Q2": q2,
        "Q3": {"droog": q3[0], "regen": q3[1]},
    }


def compute_parkeren_answers(data_dir: Path) -> dict[str, Any]:
    loc = sf.telraam_local_time("b.tijdstip")
    local_d = f"cast({loc} as date)"
    local_h = f"hour({loc})"
    y = f"year({loc})"
    con = duckdb.connect()
    d = data_dir.as_posix()
    con.execute(
        f"""
        create table bezetting as select * from read_csv('{d}/parking_bezetting.csv');
        create table parkings as select * from read_csv('{d}/parkings.csv');
        create table capaciteit as select * from read_csv('{d}/parking_capaciteit.csv');
        """
    )
    base = con.execute(
        f"""
        with hourly as (
          select b.parking_id, p.naam, {loc} as local_ts, {local_d} as local_d,
            {local_h} as local_h, {y} as y, b.vrije_plaatsen
          from bezetting b join parkings p on p.parking_id = b.parking_id
        ),
        with_cap as (
          select h.*, c.capaciteit, 1.0 - h.vrije_plaatsen::double / c.capaciteit as occ
          from hourly h
          asof join (
            select parking_id, cast(geldig_vanaf as date) as vanaf, capaciteit
            from capaciteit
          ) c on h.parking_id = c.parking_id and h.local_d >= c.vanaf
        ),
        flagged as (
          select *, vrije_plaatsen = lag(vrije_plaatsen) over (
            partition by parking_id order by local_ts
          ) as same_as_prev
          from with_cap
        ),
        streak as (
          select *, sum(case when same_as_prev then 0 else 1 end) over (
            partition by parking_id order by local_ts
          ) as streak_id from flagged
        ),
        streak_len as (
          select *, count(*) over (partition by parking_id, streak_id) as streak_n from streak
        )
        select * from streak_len where streak_n <= 6
        """
    ).fetchdf()
    con.register("base", base)
    q1 = con.execute(
        """
        select naam, avg(occ) as occ from base
        where y = 2025 and dayofweek(local_d) = 6 and local_h in (13, 14, 15, 16)
        group by 1
        """
    ).fetchall()
    q2 = con.execute(
        """
        select naam, count(*)::bigint as n from base
        where y = 2025 and naam in ('Ladeuze', 'Bruul', 'Station Kessel-Lo') and occ >= 0.95
        group by 1
        """
    ).fetchall()
    q3 = con.execute(
        """
        select avg(occ) as occ from base
        where y = 2025 and naam = 'Ladeuze' and month(local_d) = 4
        """
    ).fetchone()
    return {
        "Q1": {naam: occ for naam, occ in q1},
        "Q2": {naam: n for naam, n in q2},
        "Q3": {"Ladeuze": q3[0]},
    }


def compute_buurten_answers(data_dir: Path) -> dict[str, Any]:
    d = data_dir.as_posix()
    con = duckdb.connect()
    con.execute(
        f"""
        create table bev2022 as select * from read_csv('{d}/bevolking_2022.csv');
        create table bev2024 as select * from read_csv('{d}/bevolking_2024.csv');
        create table koten as select * from read_csv('{d}/koten.csv');
        """
    )
    rows = con.execute(
        """
        with rooms as (
          select "CD_SECTOR" as cd_sector, count(*)::bigint as rooms from koten
          where type = 'kamer' and try_cast(geregistreerd_sinds as integer) < 2024
            and (stopgezet_in is null or trim(cast(stopgezet_in as varchar)) = ''
              or try_cast(stopgezet_in as integer) >= 2024)
          group by 1
        ),
        r22 as (
          select b."CD_SECTOR" as cd_sector,
            b."TOTAL"::bigint + coalesce(r.rooms, 0) as residents
          from bev2022 b left join (
            select "CD_SECTOR" as cd_sector, count(*)::bigint as rooms from koten
            where type = 'kamer' and try_cast(geregistreerd_sinds as integer) < 2022
              and (stopgezet_in is null or trim(cast(stopgezet_in as varchar)) = ''
                or try_cast(stopgezet_in as integer) >= 2022)
            group by 1
          ) r using (cd_sector)
        ),
        r24 as (
          select b."CD_SECTOR" as cd_sector, b."TX_DESCR_SECTOR_NL" as naam,
            b."TOTAL"::bigint + coalesce(r.rooms, 0) as residents,
            replace(b."OPPERVLAKKTE IN HM²", ',', '.')::double / 100 as km2
          from bev2024 b left join rooms r using (cd_sector)
        ),
        growth as (
          select 100.0 * (r24.residents - r22.residents) / r22.residents as growth
          from r22 join r24 using (cd_sector)
          where r22.cd_sector not like '%ZZZZ%' and r22.residents >= 500
          order by growth desc limit 3
        ),
        q1 as (select row_number() over (order by growth desc) as rk, growth from growth),
        q2 as (select sum(residents)::double as inwoners from r24),
        q3 as (
          select residents::double as inwoners from r24
          where cd_sector = '24062A41-' or naam ilike '%NAAMSESTRAAT-NOORD%' limit 1
        ),
        q4 as (
          select residents / km2 as inwoners_per_km2 from r24
          where cd_sector not like '%ZZZZ%' and km2 > 0
          order by residents / km2 desc limit 1
        )
        select 'q1' as q, cast(rk as varchar) as k, growth::double as v from q1
        union all select 'q2', 'inwoners', inwoners from q2
        union all select 'q3', 'inwoners', inwoners from q3
        union all select 'q4', 'inwoners_per_km2', inwoners_per_km2 from q4
        """
    ).fetchall()
    out: dict[str, Any] = {"Q1": {}, "Q2": {}, "Q3": {}, "Q4": {}}
    for q, k, v in rows:
        key = q.upper()
        if key == "Q2":
            out[key][k] = v
        elif key == "Q3":
            out[key][k] = v
        elif key == "Q4":
            out[key][k] = v
        else:
            out["Q1"][k] = v
    return out


def compute_meldingen_answers(data_dir: Path) -> dict[str, Any]:
    import datetime as dt

    from leuven.calendars import resolution_working_days

    d = data_dir.as_posix()
    con = duckdb.connect()
    con.execute(f"create table meldingen as select * from read_csv('{d}/meldingen.csv');")
    rows = con.execute(
        """
        select melding_id, cast(gemeld_op as date) as g, cast(opgelost_op as date) as o,
          categorie, "CD_SECTOR" as cd_sector, kanaal
        from meldingen
        where status = 'opgelost' and opgelost_op is not null and kanaal != 'wijkploeg'
        """
    ).fetchall()
    q1 = sum(1 for _id, g, o, cat, _sec, _k in rows if g.year == 2025 and cat == "zwerfvuil")
    verlichting_2024 = sorted(
        [r for r in rows if r[3] == "verlichting" and r[1].year == 2024],
        key=lambda r: (r[1], r[0]),
    )
    kept: list[tuple[dt.date, str, str]] = []

    def counts_as_new(gemeld: dt.date, cat: str, sec: str) -> bool:
        for g0, c0, s0 in kept:
            if c0 == cat and s0 == sec and g0 <= gemeld and (gemeld - g0).days <= 3:
                return False
        return True

    for r in verlichting_2024:
        if counts_as_new(r[1], r[3], r[4]):
            kept.append((r[1], r[3], r[4]))
    q2 = len(kept)
    solve_days = [
        resolution_working_days(r[1], r[2])
        for r in rows
        if r[3] == "verlichting" and r[1].year == 2024 and r[2] >= r[1]
    ]
    q3 = sum(solve_days) / len(solve_days) if solve_days else 0.0
    return {
        "Q1": {"meldingen": float(q1)},
        "Q2": {"problemen": float(q2)},
        "Q3": {"dagen": q3},
    }