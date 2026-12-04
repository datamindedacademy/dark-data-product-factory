with growth as (
  select
    100.0 * (r24.residents - r22.residents) / r22.residents as growth
  from {{ ref('int_residents_2022') }} r22
  join {{ ref('int_residents_2024') }} r24 using (cd_sector)
  where r22.cd_sector not like '%ZZZZ%'
    and r22.residents >= 500
  order by growth desc
  limit 3
),
q1 as (
  select row_number() over (order by growth desc) as rk, growth from growth
),
q2 as (select sum(residents)::double as inwoners from {{ ref('int_residents_2024') }}),
q3 as (
  select residents::double as inwoners
  from {{ ref('int_residents_2024') }}
  where cd_sector = '24062A41-' or naam ilike '%NAAMSESTRAAT-NOORD%'
  limit 1
),
q4 as (
  select residents / km2 as inwoners_per_km2
  from {{ ref('int_residents_2024') }}
  where cd_sector not like '%ZZZZ%' and km2 > 0
  order by residents / km2 desc
  limit 1
)
select 'Q1' as question, cast(rk as varchar) as key, growth::double as value from q1
union all
select 'Q2', 'inwoners', inwoners from q2
union all
select 'Q3', 'inwoners', inwoners from q3
union all
select 'Q4', 'inwoners_per_km2', inwoners_per_km2 from q4