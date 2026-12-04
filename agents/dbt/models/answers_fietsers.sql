with q1 as (
  select avg(bikes) as fietsers, avg(cars) as autos
  from {{ ref('int_fietsers_daily') }}
  where straat = 'Brusselsestraat'
),
q2 as (
  select straat, b / nullif(b + c + h, 0) as share
  from {{ ref('int_fietsers_q2_share') }}
  where (b + c + h) > 0
),
q3 as (
  select
    avg(bikes) filter (where neerslag_mm = 0) as droog,
    avg(bikes) filter (where neerslag_mm >= 1) as regen
  from {{ ref('int_fietsers_daily') }}
  where straat = 'Brusselsestraat'
)
select 'Q1' as question, 'fietsers' as key, fietsers::double as value from q1
union all
select 'Q1', 'autos', autos::double from q1
union all
select 'Q2', straat, share::double from q2
union all
select 'Q3', 'droog', droog::double from q3
union all
select 'Q3', 'regen', regen::double from q3