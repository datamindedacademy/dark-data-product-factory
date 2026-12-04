with q1 as (
  select naam, avg(occ) as occ
  from {{ ref('int_parking_base') }}
  where y = 2025 and dayofweek(local_d) = 6 and local_h in (13, 14, 15, 16)
  group by 1
),
q2 as (
  select naam, count(*)::bigint as n
  from {{ ref('int_parking_base') }}
  where y = 2025 and naam in ('Ladeuze', 'Bruul', 'Station Kessel-Lo') and occ >= 0.95
  group by 1
),
q3 as (
  select avg(occ) as occ
  from {{ ref('int_parking_base') }}
  where y = 2025 and naam = 'Ladeuze' and month(local_d) = 4
)
select 'Q1' as question, naam as key, occ::double as value from q1
union all
select 'Q2', naam, n::double from q2
union all
select 'Q3', 'Ladeuze', occ::double from q3