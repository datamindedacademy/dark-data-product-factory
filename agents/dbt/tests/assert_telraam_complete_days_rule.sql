-- The macro telraam_complete_days(7, 19) returns exactly the counter-days on which all 12 local
-- hours 7..18 are present with uptime 0.5 or more, and their bikes are the sum over those hours.
-- Recomputed here hour by hour, independently of the macro.
with expected as (
    select segment_id, local_date, sum(bike) as bike
    from {{ ref('fct_telraam_hours') }}
    where local_hour between 7 and 18
    group by segment_id, local_date
    having count(*) = 12 and bool_and(uptime >= 0.5)
),

got as (
    select segment_id, local_date, bike from {{ telraam_complete_days(7, 19) }} as days
)

select coalesce(e.segment_id, g.segment_id) as segment_id, coalesce(e.local_date, g.local_date) as local_date,
       e.bike as expected_bike, g.bike as macro_bike
from expected as e
full outer join got as g using (segment_id, local_date)
where e.segment_id is null or g.segment_id is null or e.bike <> g.bike
