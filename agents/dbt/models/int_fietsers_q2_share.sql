with hr as (
  select
    year(timezone('Europe/Brussels', timezone('UTC', cast(u.date as timestamp)))) as y,
    s.straat,
    u.uptime,
    u.bike,
    u.car,
    u.heavy
  from {{ ref('stg_telraam_uren') }} u
  join {{ ref('stg_telraam_segmenten') }} s on s.segment_id = u.segment_id
  where year(timezone('Europe/Brussels', timezone('UTC', cast(u.date as timestamp)))) = 2025
)
select
  straat,
  sum(case when uptime >= 0.5 then bike else 0 end) as b,
  sum(case when uptime >= 0.5 then car else 0 end) as c,
  sum(case when uptime >= 0.5 then heavy else 0 end) as h
from hr
group by 1