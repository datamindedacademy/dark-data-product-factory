with hr as (
  select
    timezone('Europe/Brussels', timezone('UTC', cast(u.date as timestamp))) as ts,
    cast(timezone('Europe/Brussels', timezone('UTC', cast(u.date as timestamp))) as date) as d,
    hour(timezone('Europe/Brussels', timezone('UTC', cast(u.date as timestamp)))) as h,
    year(timezone('Europe/Brussels', timezone('UTC', cast(u.date as timestamp)))) as y,
    s.straat,
    u.uptime,
    u.bike,
    u.car
  from {{ ref('stg_telraam_uren') }} u
  join {{ ref('stg_telraam_segmenten') }} s on s.segment_id = u.segment_id
  where year(timezone('Europe/Brussels', timezone('UTC', cast(u.date as timestamp)))) = 2025
),
daily as (
  select
    straat,
    d,
    count(*) as n,
    min(uptime) as mu,
    sum(case when uptime >= 0.5 then bike else 0 end) as bikes,
    sum(case when uptime >= 0.5 then car else 0 end) as cars
  from hr
  where h between 7 and 18
  group by 1, 2
),
valid as (
  select *
  from daily
  where n = 12 and mu >= 0.5
    and dayofweek(d) between 1 and 5
    and d not in (
      date '2025-01-01', date '2025-04-21', date '2025-05-01', date '2025-05-29',
      date '2025-06-09', date '2025-07-21', date '2025-08-15', date '2025-11-01',
      date '2025-11-11', date '2025-12-25'
    )
)
select v.*, w.neerslag_mm
from valid v
left join {{ ref('stg_weer') }} w on w.datum = v.d