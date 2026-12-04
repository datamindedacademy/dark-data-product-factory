-- One row per counter per hour: a duplicate hour would be counted twice in every sum.
select segment_id, hour_utc, count(*) as n
from {{ ref('fct_telraam_hours') }}
group by segment_id, hour_utc
having count(*) > 1
