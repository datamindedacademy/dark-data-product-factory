with resident as (
  select
    melding_id,
    cast(gemeld_op as date) as g,
    cast(opgelost_op as date) as o,
    categorie,
    "CD_SECTOR" as cd_sector,
    kanaal
  from {{ ref('stg_meldingen') }}
  where status = 'opgelost' and opgelost_op is not null and kanaal != 'wijkploeg'
),
q1 as (
  select count(*)::double as meldingen
  from resident
  where year(g) = 2025 and categorie = 'zwerfvuil'
),
verlichting_2024 as (
  select melding_id, g, categorie, cd_sector
  from resident
  where categorie = 'verlichting' and year(g) = 2024
),
q2_rows as (
  select v.*
  from verlichting_2024 v
  where not exists (
    select 1
    from verlichting_2024 u
    where u.categorie = v.categorie
      and u.cd_sector = v.cd_sector
      and u.g <= v.g
      and (v.g - u.g) <= 3
      and (u.g < v.g or u.melding_id < v.melding_id)
  )
),
q2 as (select count(*)::double as problemen from q2_rows),
verlichting_solve as (
  select melding_id, g, o
  from resident
  where categorie = 'verlichting' and year(g) = 2024 and o >= g
),
day_counts as (
  select
    r.melding_id,
    count(*)::double as crew_days
  from verlichting_solve r,
  generate_series(r.g + interval 1 day, r.o, interval 1 day) as gs(d)
  where extract(isodow from d::date) between 1 and 5
    and not (month(d::date) = 7 and day(d::date) = 11)
  group by r.melding_id
),
q3 as (
  select avg(coalesce(d.crew_days, 0)) as dagen
  from verlichting_solve r
  left join day_counts d using (melding_id)
)
select 'Q1' as question, 'meldingen' as key, meldingen as value from q1
union all
select 'Q2', 'problemen', problemen from q2
union all
select 'Q3', 'dagen', dagen from q3