-- telraam_complete_days(7, 19, telraam_min_uptime=0.8): a day counts only when all 12 hours have an
-- uptime of at least 0.8. Recomputed from the counter hours.
with expected as (
    select segment_id, local_date, sum(bike) as bike, sum(car) as car
    from {{ ref('fct_telraam_hours') }}
    where local_hour >= 7 and local_hour < 19
    group by segment_id, local_date
    having count(*) filter (where uptime >= 0.8) = 12
),

requested as (
    select segment_id, local_date, bike, car from {{ telraam_complete_days(7, 19, telraam_min_uptime=0.8) }} as d
)

select coalesce(expected.segment_id, requested.segment_id) as segment_id,
       coalesce(expected.local_date, requested.local_date) as local_date
from expected
full outer join requested using (segment_id, local_date)
where expected.segment_id is null or requested.segment_id is null
   or expected.bike <> requested.bike or expected.car <> requested.car
